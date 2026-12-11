"""
程式目的：
    輸出 02 產生的矩陣、節點指標報表與整體網絡統計。

需要的 input 產物：
    - 完整有向圖 G_full_dir
    - ordered influencer list
    - network metrics dataframe
    - zero-degree node list
    - macro metrics dictionary

會 output 的產物：
    - data_output/02_matrix_engine_result/influencer_adjacency_matrix.csv
    - data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv
    - data_output/02_matrix_engine_result/network_metrics_report.csv
    - data_output/02_matrix_engine_result/zero_degree.json
    - data_output/02_matrix_engine_result/global_stats_temp.json
"""

import json

import networkx as nx
import pandas as pd


def build_reciprocity_matrix(G_full_dir, ordered_influencers):
    """建立 0/1/2 互追矩陣：0=無關係，1=單向追蹤，2=雙向互追。"""
    recip_matrix = pd.DataFrame(0, index=ordered_influencers, columns=ordered_influencers)

    for u in ordered_influencers:
        for v in ordered_influencers:
            if u == v:
                continue
            has_uv = G_full_dir.has_edge(u, v)
            has_vu = G_full_dir.has_edge(v, u)
            if has_uv and has_vu:
                recip_matrix.loc[u, v] = 2
            elif has_uv:
                recip_matrix.loc[u, v] = 1

    return recip_matrix


def export_matrix_engine_outputs(config, graphs, ordered_influencers, metrics_report, macro_metrics):
    """用舊版相同檔名與編碼輸出所有 02 產物。"""
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    adj_matrix = nx.to_pandas_adjacency(
        graphs.G_full_dir, nodelist=ordered_influencers, weight=1
    )
    recip_matrix = build_reciprocity_matrix(graphs.G_full_dir, ordered_influencers)

    adj_matrix.to_csv(config.ADJ_MATRIX_PATH, encoding="utf-8-sig")
    recip_matrix.to_csv(config.RECIP_MATRIX_PATH, encoding="utf-8-sig")
    metrics_report.to_csv(config.NETWORK_METRICS_PATH, index=False, encoding="utf-8-sig")

    with open(config.ZERO_DEGREE_PATH, "w", encoding="utf-8") as f:
        json.dump(graphs.zero_degree_nodes, f, ensure_ascii=False, indent=2)

    with open(config.GLOBAL_STATS_PATH, "w", encoding="utf-8") as f:
        json.dump(macro_metrics, f, ensure_ascii=False, indent=4)

    print("=> 成功產出：influencer_adjacency_matrix.csv")
    print("=> 成功產出：influencer_reciprocity_matrix.csv")
    print("=> 成功產出：network_metrics_report.csv")
    print("=> 成功產出：global_stats_temp.json")
