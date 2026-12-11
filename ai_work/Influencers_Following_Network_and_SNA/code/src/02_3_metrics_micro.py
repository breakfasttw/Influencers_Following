"""
程式目的：
    計算 02_matrix_engine.py 需要的節點層級 SNA 指標。

需要的 input 產物：
    - 02_2_graph_builder.py 建出的 GraphBundle
    - ordered influencer list
    - network_config.py 中的有向/無向圖型設定

會 output 的產物：
    本檔回傳 micro_metrics 字典，之後會組成 data_output/02_matrix_engine_result/network_metrics_report.csv。
"""

import networkx as nx


def compute_micro_metrics(graphs, ordered_influencers, metric_specs, graph_utils):
    """計算所有節點層級指標，預設圖型維持舊版做法。"""
    node_count = len(ordered_influencers)
    zero_degree_set = set(graphs.zero_degree_nodes)
    micro_metrics = {node: {} for node in ordered_influencers}

    # In / Out Degree 固定使用 directed full graph
    in_degree_dict = dict(graphs.G_full_dir.in_degree())
    out_degree_dict = dict(graphs.G_full_dir.out_degree())
    # degree_dict = dict(graphs.G_full_undir.degree())
    
    # Degree 依 config 決定 directed / undirected
    degree_spec = metric_specs["Degree"]
    degree_graph = graph_utils.select_graph_from_bundle(
        graphs, degree_spec
    )
    degree_dict = dict(degree_graph.degree())

    mutual_dict = {node: 0 for node in ordered_influencers}

    for u, v in graphs.G_full_dir.edges():
        if graphs.G_full_dir.has_edge(v, u):
            mutual_dict[u] += 1

    for node in ordered_influencers:
        in_degree = in_degree_dict.get(node, 0)
        micro_metrics[node]["in_degree"] = in_degree
        micro_metrics[node]["out_degree"] = out_degree_dict.get(node, 0)
        micro_metrics[node]["degree"] = degree_dict.get(node, 0)
        micro_metrics[node]["mutual"] = mutual_dict.get(node, 0)
        # Network_Influence_Score 公式：被追蹤數 / (母體人數 - 1)。
        micro_metrics[node]["network_influence_score"] = round(
            in_degree / (node_count - 1), 2
        )

    # 下列中心性/聚類指標由規格表控制 full/filtered、有向/無向與加權方式。

    # betweenness
    betweenness_spec = metric_specs["Betweenness_Centrality"]
    betweenness_graph = graph_utils.select_graph_from_bundle(
        graphs, betweenness_spec
    )
    betweenness_weight = graph_utils.get_weight_argument(
        betweenness_spec, path_metric=True
    )
    betweenness_dict = nx.betweenness_centrality(
        betweenness_graph, weight=betweenness_weight
    )
    # local_clustering
    clustering_spec = metric_specs["Local_Clustering_Coefficient"]
    clustering_graph = graph_utils.select_graph_from_bundle(
        graphs, clustering_spec
    )
    clustering_weight = graph_utils.get_weight_argument(clustering_spec)
    local_clustering_dict = nx.clustering(clustering_graph, weight=clustering_weight)
    # corenes
    coreness_spec = metric_specs["Core-periphery_Coreness"]
    coreness_graph = graph_utils.select_graph_from_bundle(
        graphs, coreness_spec
    )
    coreness_dict = nx.core_number(coreness_graph)
    # eigenvector
    eigenvector_spec = metric_specs["Eigenvector_Centrality"]
    eigenvector_graph = graph_utils.select_graph_from_bundle(
        graphs, eigenvector_spec
    )
    eigenvector_weight = graph_utils.get_weight_argument(eigenvector_spec)
    eigenvector_dict = _compute_eigenvector_by_component(
        eigenvector_graph, eigenvector_weight
    )

    for node in ordered_influencers:
        if node in zero_degree_set:
            micro_metrics[node]["betweenness"] = 0.0
            micro_metrics[node]["eigenvector"] = 0.0
            micro_metrics[node]["local_clustering"] = 0.0
            micro_metrics[node]["coreness"] = 0
            continue

        micro_metrics[node]["betweenness"] = betweenness_dict.get(node, 0.0)
        micro_metrics[node]["eigenvector"] = eigenvector_dict.get(node, 0.0)
        micro_metrics[node]["local_clustering"] = local_clustering_dict.get(node, 0.0)
        micro_metrics[node]["coreness"] = coreness_dict.get(node, 0)

    return micro_metrics


def _compute_eigenvector_by_component(graph, weight=None):
    """分 connected component 計算 Eigenvector Centrality，避免非連通圖失敗。"""
    eigenvector_dict = {}

    if graph.is_directed():
        components = nx.weakly_connected_components(graph)
    else:
        components = nx.connected_components(graph)

    for component in components:
        subgraph = graph.subgraph(component)
        if len(subgraph) <= 1:
            continue

        try:
            eigenvector_dict.update(nx.eigenvector_centrality_numpy(subgraph, weight=weight))
        except Exception:
            try:
                eigenvector_dict.update(
                    nx.eigenvector_centrality(subgraph, max_iter=2000, weight=weight)
                )
            except Exception as exc:
                print(f"警告：Eigenvector 計算失敗，該區塊節點記為 0。原因：{exc}")

    return eigenvector_dict


def assemble_metrics_dataframe(master_df, ordered_influencers, micro_metrics, attr_maps, total_following_path):
    """將節點指標、母體屬性與 distinct_following 合併為最終報表。"""
    import os
    import pandas as pd

    # 組裝微觀報表與外部追蹤數
    metrics_report = pd.DataFrame(
        {
            "Original_Rank": master_df["order"]
            if "order" in master_df.columns
            else range(1, len(ordered_influencers) + 1),
            "Person_Name": ordered_influencers,
            "In_Degree (被追蹤數)": [
                micro_metrics[n]["in_degree"] for n in ordered_influencers
            ],
            "Out_Degree (主動追蹤數)": [
                micro_metrics[n]["out_degree"] for n in ordered_influencers
            ],
            "Degree (度數)": [
                micro_metrics[n]["degree"] for n in ordered_influencers
            ],
            "Mutual_Follow (互追數)": [
                micro_metrics[n]["mutual"] for n in ordered_influencers
            ],
            "Network_Influence_Score": [
                micro_metrics[n]["network_influence_score"] for n in ordered_influencers
            ],
            "Betweenness_Centrality": [
                round(micro_metrics[n]["betweenness"], 6) for n in ordered_influencers
            ],
            "Eigenvector_Centrality": [
                round(micro_metrics[n]["eigenvector"], 6) for n in ordered_influencers
            ],
            "Local_Clustering_Coefficient": [
                round(micro_metrics[n]["local_clustering"], 6)
                for n in ordered_influencers
            ],
            "Core-periphery_Coreness": [
                micro_metrics[n]["coreness"] for n in ordered_influencers
            ],
            "ig_url": [attr_maps["url"].get(n, "") for n in ordered_influencers],
            "posts": [attr_maps["posts"].get(n, "") for n in ordered_influencers],
            "Followers": [attr_maps["followers"].get(n, "") for n in ordered_influencers],
            "Following": [attr_maps["following"].get(n, "") for n in ordered_influencers],
            "category": [attr_maps["category"].get(n, "") for n in ordered_influencers],
        }
    )

    # 整合外部追蹤數 (distinct_following)
    if os.path.exists(total_following_path):
        total_df = pd.read_csv(total_following_path)
        total_df["source"] = total_df["source"].str.strip().str.replace(" ", "-")
        follow_map = dict(zip(total_df["source"], total_df["distinct_following"]))
        metrics_report["distinct_following"] = (
            metrics_report["Person_Name"].map(follow_map).fillna(0).astype(int)
        )
    else:
        metrics_report["distinct_following"] = 0

    return metrics_report
