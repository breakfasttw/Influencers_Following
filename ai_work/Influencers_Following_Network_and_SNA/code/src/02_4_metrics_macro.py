"""
程式目的：
    計算 02_matrix_engine.py 需要的整體網絡 SNA 指標。

需要的 input 產物：
    - 02_2_graph_builder.py 建出的 GraphBundle
    - network_config.py 中的有向/無向圖型設定

會 output 的產物：
    本檔回傳 macro_metrics 字典，之後會輸出成 data_output/02_matrix_engine_result/global_stats_temp.json。
"""

import networkx as nx


def compute_macro_metrics(graphs, ordered_influencers, metric_specs, graph_utils):
    """計算全網層級指標，預設維持舊版有向圖做法。"""
    node_count = len(ordered_influencers)
    macro_metrics = {"母體數": node_count, "0-Degree": len(graphs.zero_degree_nodes)}

    density_graph = graph_utils.select_graph_from_bundle(graphs, metric_specs["Density"])
    # Density 公式由 NetworkX 計算：實際邊數 / 可能邊數。
    macro_metrics["密度(Density)"] = nx.density(density_graph)

    if len(graphs.G_filtered_dir) == 0:
        macro_metrics.update(
            {
                "密度去0(Density_0)": 0,
                "互惠率(Reciprocity)": 0,
                "傳遞性(Transitivity)": 0,
                "團體凝聚力(Avg Clustering)": 0,
                "同質性係數(Assortativity)": 0,
                "核心邊陲結構適配度(Core-periphery Structure Fit)": 0,
            }
        )
        return macro_metrics

    density_0_graph = graph_utils.select_graph_from_bundle(graphs, metric_specs["Density_0"])
    reciprocity_graph = graph_utils.select_graph_from_bundle(graphs, metric_specs["Reciprocity"])
    transitivity_graph = graph_utils.select_graph_from_bundle(graphs, metric_specs["Transitivity"])
    avg_clustering_spec = metric_specs["Avg_Clustering"]
    avg_clustering_graph = graph_utils.select_graph_from_bundle(graphs, avg_clustering_spec)
    avg_clustering_weight = graph_utils.get_weight_argument(avg_clustering_spec)
    assortativity_graph = graph_utils.select_graph_from_bundle(graphs, metric_specs["Assortativity"])

    macro_metrics["密度去0(Density_0)"] = nx.density(density_0_graph)
    macro_metrics["互惠率(Reciprocity)"] = nx.reciprocity(reciprocity_graph)
    macro_metrics["傳遞性(Transitivity)"] = nx.transitivity(transitivity_graph)
    macro_metrics["團體凝聚力(Avg Clustering)"] = nx.average_clustering(
        avg_clustering_graph, weight=avg_clustering_weight
    )

    try:
        macro_metrics["同質性係數(Assortativity)"] = nx.degree_assortativity_coefficient(
            assortativity_graph
        )
    except Exception:
        macro_metrics["同質性係數(Assortativity)"] = 0.0

    # Coreness 本身沿用舊版無向圖；核心節點子圖 density 可由 config 切換圖型。
    c_nums = nx.core_number(graphs.G_filtered_undir)
    max_core_val = max(c_nums.values()) if c_nums else 0
    core_nodes = [node for node, c_num in c_nums.items() if c_num == max_core_val]
    core_density_graph = graph_utils.select_graph_from_bundle(
        graphs, metric_specs["Core-periphery_Structure_Fit"]
    )

    if len(core_nodes) > 1:
        macro_metrics["核心邊陲結構適配度(Core-periphery Structure Fit)"] = nx.density(
            core_density_graph.subgraph(core_nodes)
        )
    else:
        macro_metrics["核心邊陲結構適配度(Core-periphery Structure Fit)"] = 0.0

    return macro_metrics
