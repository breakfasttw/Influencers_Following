"""
程式目的：
    第 02 階段入口程式，負責產製矩陣、節點層級 SNA 指標與整體網絡指標。

需要的 input 產物：
    - data_input/Aisa200_ig.csv
    - data_output/01_make_edge_list_result/username_edge_list.csv
    - data_output/01_make_edge_list_result/username_total_following.csv

會 output 的產物：
    - data_output/02_matrix_engine_result/influencer_adjacency_matrix.csv
    - data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv
    - data_output/02_matrix_engine_result/network_metrics_report.csv
    - data_output/02_matrix_engine_result/zero_degree.json
    - data_output/02_matrix_engine_result/global_stats_temp.json

調整參數的位置：
    請優先修改 src/02_1_network_config.py。演算法計算方式維持原始版本。
"""

from pathlib import Path
import importlib.util
import sys


SRC_DIR = Path(__file__).resolve().parent / "src"


def _load_module(alias, filename):
    """依檔案路徑載入 src 模組，處理檔名含有 hyphen 無法直接 import 的情況。"""
    path = SRC_DIR / filename
    spec = importlib.util.spec_from_file_location(alias, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[alias] = module
    spec.loader.exec_module(module)
    return module


config = _load_module("network_config_02", "02_1_network_config.py")
graph_builder = _load_module("graph_builder_02", "02_2_graph_builder.py")
metrics_micro = _load_module("metrics_micro_02", "02_3_metrics_micro.py")
metrics_macro = _load_module("metrics_macro_02", "02_4_metrics_macro.py")
matrix_exporter = _load_module("matrix_exporter_02", "02_5_matrix_exporter.py")
sna_graph_utils = _load_module("sna_graph_utils_02", "02_0_sna_graph_utils.py")


def run_matrix_engine():
    """依照既有順序執行：讀資料、建圖、算指標、輸出檔案。"""
    print("--- 執行 02：產製矩陣、微觀與宏觀 SNA 指標 ---")

    if not config.MASTER_LIST_PATH.exists():
        print(f"錯誤：找不到母體名單檔案 {config.MASTER_LIST_PATH}")
        return
    if not config.EDGE_LIST_PATH.exists():
        print(f"錯誤：找不到 edge list 檔案 {config.EDGE_LIST_PATH}")
        return

    master_df, ordered_influencers, attr_maps = graph_builder.load_master_data(
        config.MASTER_LIST_PATH
    )
    graphs = graph_builder.build_dual_networks(
        config.EDGE_LIST_PATH, ordered_influencers
    )

    # 微觀 SNA 指標：包含 degree、中心性、clustering、coreness。
    micro_metrics = metrics_micro.compute_micro_metrics(
        graphs, ordered_influencers, config.MICRO_SNA_METRIC_SPECS, sna_graph_utils
    )
    # 宏觀 SNA 指標：包含 density、reciprocity、transitivity 等全網指標。
    macro_metrics = metrics_macro.compute_macro_metrics(
        graphs, ordered_influencers, config.MACRO_SNA_METRIC_SPECS, sna_graph_utils
    )

    metrics_report = metrics_micro.assemble_metrics_dataframe(
        master_df,
        ordered_influencers,
        micro_metrics,
        attr_maps,
        config.TOTAL_FOLLOWING_PATH,
    )

    matrix_exporter.export_matrix_engine_outputs(
        config, graphs, ordered_influencers, metrics_report, macro_metrics
    )

    print("=> 02 執行完畢。\n")


if __name__ == "__main__":
    run_matrix_engine()
