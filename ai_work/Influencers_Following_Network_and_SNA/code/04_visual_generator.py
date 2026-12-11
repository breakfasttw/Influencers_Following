"""
程式目的：
    第 04 階段入口程式，負責輸出社群報表、社群網絡圖、web JSON 與總表。

需要的 input 產物：
    - data_output/02_matrix_engine_result/network_metrics_report.csv
    - data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv
    - data_output/03_community_compute_result/community_master.json
    - data_output/02_matrix_engine_result/global_stats_temp.json

會 output 的產物：
    - data_output/04_visual_generator_result/{Algorithm}/community_grouping_report_final{suffix}.csv
    - data_output/04_visual_generator_result/{Algorithm}/social_network_graph_weighted{suffix}.png
    - data_output/04_visual_generator_result/{Algorithm}/nodes_edges{suffix}.json
    - data_output/04_visual_generator_result/network_summary.json

調整參數的位置：
    請優先修改 src/02_1_network_config.py。輸出格式與視覺化做法維持原始版本。
"""

from pathlib import Path
import importlib.util
import json
import sys

import networkx as nx
import pandas as pd



SRC_DIR = Path(__file__).resolve().parent / "src"


def _load_module(alias, filename):
    """依檔案路徑載入 src 模組，處理檔名含有 hyphen 無法直接 import 的情況。"""
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(alias, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    return module


config = _load_module("network_config_04", "02_1_network_config.py")
community_report_exporter = _load_module(
    "community_report_exporter_04", "04_1_community_report_exporter.py"
)

network_visualizer = _load_module(
    "network_visualizer_04", "04_2_network_visualizer.py"
)
web_json_exporter = _load_module(
    "web_json_exporter_04", "04_3_web_json_exporter.py"
)
network_summary_exporter = _load_module(
    "network_summary_exporter_04", "04_4_network_summary_exporter.py"
)



def load_analysis_data():
    """讀取 04 需要的 02 與 03 輸出產物。"""
    required_paths = [
        config.NETWORK_METRICS_PATH,
        config.RECIP_MATRIX_PATH,
        config.COMMUNITY_MASTER_PATH,
        config.GLOBAL_STATS_PATH,
    ]
    missing_paths = [path for path in required_paths if not path.exists()]
    if missing_paths:
        raise FileNotFoundError(f"錯誤：找不到必要檔案 {missing_paths}")

    metrics_df = pd.read_csv(config.NETWORK_METRICS_PATH)
    recip_df = pd.read_csv(config.RECIP_MATRIX_PATH, index_col=0)

    with open(config.COMMUNITY_MASTER_PATH, "r", encoding="utf-8") as f:
        comm_data = json.load(f)

    with open(config.GLOBAL_STATS_PATH, "r", encoding="utf-8") as f:
        global_stats = json.load(f)

    return metrics_df, recip_df, comm_data, global_stats


def get_algorithm_config(alg_name):
    """依演算法名稱取得輸出資料夾與 suffix，維持舊版檔名規則。"""
    suffix = config.ALGORITHM_SUFFIX.get(alg_name, f"_{alg_name.lower()}")
    output_dir = config.VISUAL_OUTPUT_DIR / alg_name
    output_dir.mkdir(parents=True, exist_ok=True)
    return suffix, output_dir


def build_visual_graphs(config, recip_df, active_nodes):
    """由 reciprocity matrix 建立繪圖用有向圖與 layout 用無向圖。"""
    G_draw = nx.DiGraph()
    G_layout = nx.Graph()
    G_draw.add_nodes_from(active_nodes)
    G_layout.add_nodes_from(active_nodes)

    # 維持舊版 pair iteration 與單向邊規則：互追=2，單向追蹤=1。
    for i, u in enumerate(active_nodes):
        for v in active_nodes[i + 1 :]:
            rel = recip_df.at[u, v]
            if rel == 2:
                G_draw.add_edge(
                    u, v, weight=config.EDGE_WEIGHT_MUTUAL, type="mutual"
                )
                G_draw.add_edge(
                    v, u, weight=config.EDGE_WEIGHT_MUTUAL, type="mutual"
                )
                G_layout.add_edge(u, v, weight=config.EDGE_WEIGHT_MUTUAL)
            elif rel == 1:
                G_draw.add_edge(
                    u, v, weight=config.EDGE_WEIGHT_SINGLE, type="single"
                )
                G_layout.add_edge(u, v, weight=config.EDGE_WEIGHT_SINGLE)

    return G_draw, G_layout


def run_visual_generator():
    """依序輸出每個演算法的 CSV、PNG、JSON，最後整合 network_summary.json。"""
    print("--- 執行 04：社群視覺化與總表整合 ---")

    try:
        metrics_df, recip_df, comm_data, global_stats = load_analysis_data()
        metrics_lookup = metrics_df.set_index("Person_Name").to_dict("index")
        all_users = set(metrics_df["Person_Name"].astype(str))

        for alg_name, result in comm_data.items():
            print(f"\n>> 處理演算法：{alg_name}")

            suffix, output_dir = get_algorithm_config(alg_name)
            communities = result["membership"]
            q_score = result["modularity"]

            active_nodes = [node for group in communities for node in group]
            zero_nodes = sorted(list(all_users - set(active_nodes)))
            zero_count = len(zero_nodes)

            leader_map = community_report_exporter.export_grouping_csv(
                communities, metrics_lookup, zero_nodes, output_dir, suffix
            )

            G_draw, G_layout = build_visual_graphs(config, recip_df, active_nodes)

            network_visualizer.draw_network_map(
                config,
                G_draw,
                G_layout,
                communities,
                metrics_lookup,
                leader_map,
                alg_name,
                q_score,
                zero_count,
                output_dir,
                suffix,
            )

            web_json_exporter.export_web_json(
                config, G_draw, communities, metrics_lookup, result, output_dir, suffix
            )

        network_summary_exporter.generate_network_summary(
            config, global_stats, comm_data
        )

    except Exception as exc:
        print(f"執行出錯：{exc}")


if __name__ == "__main__":
    run_visual_generator()
