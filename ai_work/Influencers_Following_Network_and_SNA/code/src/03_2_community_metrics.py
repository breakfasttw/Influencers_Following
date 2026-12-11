"""
程式目的：
    計算 03_community_compute.py 需要的中觀層次社群 SNA 指標。

需要的 input 產物：
    - 排除 0-Degree 後的有向圖與無向圖
    - community membership
    - zero-degree node list
    - network_config.py 中的中觀指標圖型設定

會 output 的產物：
    本檔回傳中觀指標字典，之後會被寫入 data_output/03_community_compute_result/community_master.json。
"""

import numpy as np
import networkx as nx


def compute_meso_metrics(
    G_filtered_dir,
    G_filtered_undir,
    membership,
    zero_degree_nodes,
    metric_specs,
    graph_utils,
):
    """計算社群層級與節點在社群內的位置指標。"""
    meso_results = {
        "Cluster_Density": {},
        "Inter_cluster_Edge_Density": {},
        "Node_Metrics": {},
    }

    node_to_cluster = {}
    # Cluster_Density：每個社群內部的連結密度。
    for cid, members in enumerate(membership):
        for node in members:
            node_to_cluster[node] = cid

    cluster_density_graph = graph_utils.select_filtered_graph(
        G_filtered_dir, G_filtered_undir, metric_specs["Cluster_Density"]
    )
    inter_cluster_graph = graph_utils.select_filtered_graph(
        G_filtered_dir, G_filtered_undir, metric_specs["Inter_cluster_Edge_Density"]
    )
    within_degree_graph = graph_utils.select_filtered_graph(
        G_filtered_dir, G_filtered_undir, metric_specs["Within_module_Degree"]
    )
    participation_graph = graph_utils.select_filtered_graph(
        G_filtered_dir, G_filtered_undir, metric_specs["Participation_Coefficient"]
    )

    for cid, members in enumerate(membership):
        group_name = f"Group_{cid}"
        if len(members) > 1:
            meso_results["Cluster_Density"][group_name] = nx.density(
                cluster_density_graph.subgraph(members)
            )
        else:
            meso_results["Cluster_Density"][group_name] = 0.0

    # Inter_cluster_Edge_Density：兩個社群之間的實際邊數 / 可能邊數。
    for cid1, members1 in enumerate(membership):
        g1_name = f"Group_{cid1}"
        meso_results["Inter_cluster_Edge_Density"][g1_name] = {}

        for cid2, members2 in enumerate(membership):
            if cid1 == cid2:
                continue

            g2_name = f"Group_{cid2}"
            if len(members1) == 0 or len(members2) == 0:
                meso_results["Inter_cluster_Edge_Density"][g1_name][g2_name] = 0.0
                continue

            edges_between = len(list(nx.edge_boundary(inter_cluster_graph, members1, members2)))
            possible_edges = len(members1) * len(members2)
            meso_results["Inter_cluster_Edge_Density"][g1_name][g2_name] = (
                edges_between / possible_edges
            )

    for cid, members in enumerate(membership):
        # Within-module Degree：群內 degree 的 z-score，舊版使用無向子圖計算。
        subgraph = within_degree_graph.subgraph(members)
        if subgraph.is_directed():
            subgraph = subgraph.to_undirected()

        in_cluster_degrees = {node: subgraph.degree(node) for node in members}
        if in_cluster_degrees:
            mean_k = np.mean(list(in_cluster_degrees.values()))
            std_k = np.std(list(in_cluster_degrees.values()))
        else:
            mean_k, std_k = 0, 0

        for node in members:
            meso_results["Node_Metrics"].setdefault(node, {})
            # z-score 公式：(節點群內 degree - 群平均 degree) / 群內 degree 標準差。
            if std_k > 0:
                z_score = (in_cluster_degrees[node] - mean_k) / std_k
            else:
                z_score = 0.0
            meso_results["Node_Metrics"][node]["Within_module_Degree"] = round(
                z_score, 4
            )

    # Participation Coefficient：節點連結分散到不同社群的程度，越高代表越跨群。
    for node in participation_graph.nodes():
        meso_results["Node_Metrics"].setdefault(node, {})
        total_degree = participation_graph.degree(node)
        if total_degree == 0:
            meso_results["Node_Metrics"][node]["Participation_Coefficient"] = 0.0
            continue

        cluster_links = {}
        for neighbor in nx.all_neighbors(participation_graph, node):
            if neighbor in node_to_cluster:
                n_cid = node_to_cluster[neighbor]
                cluster_links[n_cid] = cluster_links.get(n_cid, 0) + 1

        # P = 1 - sum((連到各群的 degree / 總 degree)^2)。
        sum_sq = sum((links / total_degree) ** 2 for links in cluster_links.values())
        meso_results["Node_Metrics"][node]["Participation_Coefficient"] = round(
            1.0 - sum_sq, 4
        )

    for node in zero_degree_nodes:
        meso_results["Node_Metrics"][node] = {
            "Within_module_Degree": 0.0,
            "Participation_Coefficient": 0.0,
        }

    return meso_results
