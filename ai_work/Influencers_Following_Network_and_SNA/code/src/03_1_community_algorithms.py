"""
程式目的：
    執行 03_community_compute.py 需要的社群偵測演算法。

需要的 input 產物：
    - data_output/01_make_edge_list_result/username_edge_list.csv
    - data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv
    - data_output/02_matrix_engine_result/zero_degree.json
    - network_config.py 中的社群演算法參數

會 output 的產物：
    本檔回傳記憶體中的演算法結果字典，之後由 03_3_community_exporter.py
    輸出成 data_output/03_community_compute_result/community_master.json。
"""

import igraph as ig
import networkx as nx
import pandas as pd
from networkx.algorithms import community


def prepare_community_graphs(edge_list_path, recip_matrix_path, zero_degree_path, json_loader):
    """讀取 02 的輸出，建立社群偵測需要的 NetworkX 與 igraph 圖物件。"""
    df_edges = pd.read_csv(edge_list_path)
    recip_df = pd.read_csv(recip_matrix_path, index_col=0)
    zero_degree_nodes = json_loader(zero_degree_path)

    # source -> target 代表 source 追蹤 target，先保留完整有向圖。
    G_full_dir = nx.from_pandas_edgelist(
        df_edges, source="source", target="target", create_using=nx.DiGraph()
    )
    ordered_influencers = list(recip_df.index)
    G_full_dir.add_nodes_from(ordered_influencers)

    # 社群偵測只使用排除 0-Degree 孤島後的網絡。
    G_filtered_dir = G_full_dir.copy()
    G_filtered_dir.remove_nodes_from(zero_degree_nodes)
    G_filtered_undir = G_filtered_dir.to_undirected()

    # Walktrap 使用 igraph 的無向加權圖。
    node_names = list(G_filtered_undir.nodes())
    node_map = {name: idx for idx, name in enumerate(node_names)}

    edges = []
    weights = []
    processed_pairs = set()

    for u, v in G_filtered_undir.edges():
        pair = tuple(sorted((u, v)))
        if pair in processed_pairs:
            continue

        # Walktrap 的無向邊權重規則：互追=2，單向追蹤=1。
        weight = 2.0 if recip_df.at[u, v] == 2 else 1.0
        edges.append((node_map[u], node_map[v]))
        weights.append(weight)
        processed_pairs.add(pair)

    g_ig = ig.Graph(n=len(node_names), edges=edges, directed=False)
    g_ig.es["weight"] = weights

    return G_filtered_dir, G_filtered_undir, g_ig, node_names, zero_degree_nodes


def apply_community_limit(communities, community_limit):
    """保留最大的 N 個社群，其餘小社群合併為最後一群。"""
    sorted_comm = sorted(communities, key=len, reverse=True)

    if len(sorted_comm) <= community_limit:
        return sorted_comm

    top_groups = sorted_comm[:community_limit]
    others = []
    for extra_comm in sorted_comm[community_limit:]:
        others.extend(extra_comm)

    if others:
        top_groups.append(others)
    return top_groups


def compute_walktrap_algorithm(
    config,
    G_filtered_dir,
    G_filtered_undir,
    g_ig,
    node_names,
    zero_degree_nodes,
    compute_meso_metrics,
    graph_utils,
):
    """執行 igraph Walktrap，沿用舊版的加權無向圖設定。"""
    print("正在執行 Walktrap 演算法...")

    # weights='weight' 代表互追關係會比單向追蹤有更高權重。
    weights = "weight" if config.WALKTRAP_USE_WEIGHT else None
    wt_dendrogram = g_ig.community_walktrap(weights=weights, steps=config.WALKTRAP_STEPS)
    comm_result = wt_dendrogram.as_clustering()

    groups = {}
    for idx, group_id in enumerate(comm_result.membership):
        name = node_names[idx]
        groups.setdefault(group_id, []).append(name)

    raw_communities = list(groups.values())
    final_communities = apply_community_limit(raw_communities, config.COMMUNITY_LIMIT)

    meso_metrics = compute_meso_metrics(
        G_filtered_dir,
        G_filtered_undir,
        final_communities,
        zero_degree_nodes,
        config.MESO_SNA_METRIC_SPECS,
        graph_utils,
    )

    return {
        "modularity": comm_result.modularity,
        "Cluster_Density": meso_metrics["Cluster_Density"],
        "Inter_cluster_Edge_Density": meso_metrics["Inter_cluster_Edge_Density"],
        "membership": final_communities,
        "node_metrics": meso_metrics["Node_Metrics"],
        "params": {"steps": config.WALKTRAP_STEPS},
    }


def compute_louvain_algorithm(
    config,
    G_filtered_dir,
    G_filtered_undir,
    zero_degree_nodes,
    compute_meso_metrics,
    graph_utils,
):
    """執行 NetworkX Louvain，並用固定 seed 確保分群結果可重現。"""
    print("正在執行 Louvain 演算法...")

    # resolution 控制社群切分尺度；seed 固定隨機起點，避免每次結果不同。
    comm_set = community.louvain_communities(
        G_filtered_undir,
        weight=config.LOUVAIN_WEIGHT,
        resolution=config.LOUVAIN_RESOLUTION,
        seed=config.LOUVAIN_SEED,
    )
    communities = [list(c) for c in comm_set]
    modularity = community.modularity(G_filtered_undir, comm_set)

    final_communities = apply_community_limit(communities, config.COMMUNITY_LIMIT)
    meso_metrics = compute_meso_metrics(
        G_filtered_dir,
        G_filtered_undir,
        final_communities,
        zero_degree_nodes,
        config.MESO_SNA_METRIC_SPECS,
        graph_utils,
    )

    return {
        "modularity": modularity,
        "Cluster_Density": meso_metrics["Cluster_Density"],
        "Inter_cluster_Edge_Density": meso_metrics["Inter_cluster_Edge_Density"],
        "membership": final_communities,
        "node_metrics": meso_metrics["Node_Metrics"],
        "params": {"resolution": config.LOUVAIN_RESOLUTION, "seed": config.LOUVAIN_SEED},
    }


def compute_greedy_algorithm(
    config,
    G_filtered_dir,
    G_filtered_undir,
    zero_degree_nodes,
    compute_meso_metrics,
    graph_utils,
):
    """執行 NetworkX Greedy Modularity 社群偵測。"""
    print("正在執行 Greedy Modularity 演算法...")
    comm_set = list(
        community.greedy_modularity_communities(
            G_filtered_undir, weight=config.GREEDY_WEIGHT
        )
    )
    communities = [list(c) for c in comm_set]
    modularity = community.modularity(G_filtered_undir, comm_set)

    final_communities = apply_community_limit(communities, config.COMMUNITY_LIMIT)
    meso_metrics = compute_meso_metrics(
        G_filtered_dir,
        G_filtered_undir,
        final_communities,
        zero_degree_nodes,
        config.MESO_SNA_METRIC_SPECS,
        graph_utils,
    )

    return {
        "modularity": modularity,
        "Cluster_Density": meso_metrics["Cluster_Density"],
        "Inter_cluster_Edge_Density": meso_metrics["Inter_cluster_Edge_Density"],
        "membership": final_communities,
        "node_metrics": meso_metrics["Node_Metrics"],
        "params": {},
    }
