"""
程式目的：
    輸出 04_visual_generator.py 的最終網絡摘要。

需要的 input 產物：
    - data_output/02_matrix_engine_result/global_stats_temp.json
    - data_output/03_community_compute_result/community_master.json

會 output 的產物：
    - data_output/04_visual_generator_result/network_summary.json
"""

import json


def generate_network_summary(config, global_stats, comm_data):
    """整合宏觀 SNA 指標與三種社群演算法摘要，輸出 network_summary.json。"""
    print("\n--- 整合演算法數據報表 (network_summary.json) ---")
    summary = global_stats.copy()

    for algo in ["Greedy", "Louvain", "Walktrap"]:
        if algo in comm_data:
            summary[algo] = {
                "Group_Count": len(comm_data[algo]["membership"]),
                "Group_Size": [len(c) for c in comm_data[algo]["membership"]],
                "Modularity_Score_Q": round(comm_data[algo]["modularity"], 6),
                "Cluster Density": comm_data[algo].get("Cluster_Density", {}),
                "Inter-cluster Edge Density": comm_data[algo].get(
                    "Inter_cluster_Edge_Density", {}
                ),
            }

    with open(config.NETWORK_SUMMARY_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=4)

    print(f"最終摘要已寫入: {config.NETWORK_SUMMARY_PATH}")
