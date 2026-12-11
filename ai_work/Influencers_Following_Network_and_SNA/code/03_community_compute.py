"""
程式目的：
    第 03 階段入口程式，負責執行社群偵測與中觀層次 SNA 指標計算。

需要的 input 產物：
    - data_output/01_make_edge_list_result/username_edge_list.csv
    - data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv
    - data_output/02_matrix_engine_result/zero_degree.json

會 output 的產物：
    - data_output/03_community_compute_result/community_master.json
    - data_output/03_community_compute_result/parameter.json

調整參數的位置：
    請優先修改 src/02_1_network_config.py。
    演算法計算方式維持原始版本；Louvain 已加入固定 seed。
"""

from pathlib import Path
from datetime import datetime
import importlib.util
import sys
import json


SRC_DIR = Path(__file__).resolve().parent / "src"


def _load_module(alias, filename):
    """依檔案路徑載入 src 模組，處理檔名含有 hyphen 無法直接 import 的情況。"""
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(alias, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    return module


config = _load_module("network_config_03", "02_1_network_config.py")
network_config = config
community_algorithms = _load_module(
    "community_algorithms_03", "03_1_community_algorithms.py"
)
community_metrics = _load_module(
    "community_metrics_03", "03_2_community_metrics.py"
)
community_exporter = _load_module(
    "community_exporter_03", "03_3_community_exporter.py"
)
sna_graph_utils = _load_module("sna_graph_utils_03", "02_0_sna_graph_utils.py")




def run_community_compute():
    """依序執行 Walktrap、Louvain、Greedy，最後輸出 community_master.json。"""
    print("--- 執行 03：社群分群與中觀 SNA 指標 ---")

    required_paths = [
        config.EDGE_LIST_PATH,
        config.RECIP_MATRIX_PATH,
        config.ZERO_DEGREE_PATH,
    ]
    missing_paths = [path for path in required_paths if not path.exists()]
    if missing_paths:
        print(f"錯誤：找不到必要檔案 {missing_paths}")
        return

    try:
        (
            G_filtered_dir,
            G_filtered_undir,
            g_ig,
            node_names,
            zero_degree_nodes,
        ) = community_algorithms.prepare_community_graphs(
            config.EDGE_LIST_PATH,
            config.RECIP_MATRIX_PATH,
            config.ZERO_DEGREE_PATH,
            community_exporter.load_json,
        )

        # 三種演算法都使用同一份排除 0-Degree 後的網絡，方便後續比較 Q 度。
        final_results = {}
        final_results["Walktrap"] = community_algorithms.compute_walktrap_algorithm(
            config,
            G_filtered_dir,
            G_filtered_undir,
            g_ig,
            node_names,
            zero_degree_nodes,
            community_metrics.compute_meso_metrics,
            sna_graph_utils,
        )
        final_results["Louvain"] = community_algorithms.compute_louvain_algorithm(
            config,
            G_filtered_dir,
            G_filtered_undir,
            zero_degree_nodes,
            community_metrics.compute_meso_metrics,
            sna_graph_utils,
        )
        final_results["Greedy"] = community_algorithms.compute_greedy_algorithm(
            config,
            G_filtered_dir,
            G_filtered_undir,
            zero_degree_nodes,
            community_metrics.compute_meso_metrics,
            sna_graph_utils,
        )

        community_exporter.export_community_results(config, final_results)

        print("\n[演算法模組 Q 度摘要]")
        for alg, data in final_results.items():
            print(f"- {alg}: {data['modularity']:.4f} (分群數: {len(data['membership'])})")

    except Exception as exc:
        print(f"執行過程中發生錯誤：{exc}")


if __name__ == "__main__":
    run_community_compute()
    # 透過已載入的 sna_graph_utils 模組執行，傳入 network_config
    sna_graph_utils.write_config_to_json(network_config)
