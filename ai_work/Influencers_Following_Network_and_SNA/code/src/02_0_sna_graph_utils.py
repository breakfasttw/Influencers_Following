"""
程式目的：
    將 02_1_network_config.py 中的 SNA 指標規格表轉換成實際使用的 graph
    與 NetworkX weight 參數，讓各個指標不用重複撰寫 full/filtered、
    directed/undirected 的判斷邏輯。

需要的 input 產物：
    - GraphBundle，或一組 filtered directed / undirected graph
    - 單一 SNA 指標的 spec dictionary

會 output 的產物：
    本檔不直接輸出檔案；只回傳 graph 或 weight 參數。
"""
from pathlib import Path
from datetime import datetime
import json

def select_graph_from_bundle(graphs, metric_spec):
    """依 graph_mode 與 zero_degree_scope，從 GraphBundle 選出正確圖物件。"""
    graph_mode = metric_spec.get("graph_mode")
    zero_degree_scope = metric_spec.get("zero_degree_scope")

    if zero_degree_scope == "full" and graph_mode == "directed":
        return graphs.G_full_dir
    if zero_degree_scope == "full" and graph_mode == "undirected":
        return graphs.G_full_undir
    if zero_degree_scope == "filtered" and graph_mode == "directed":
        return graphs.G_filtered_dir
    if zero_degree_scope == "filtered" and graph_mode == "undirected":
        return graphs.G_filtered_undir

    raise ValueError(
        f"Unsupported graph spec: graph_mode={graph_mode}, "
        f"zero_degree_scope={zero_degree_scope}"
    )


def select_filtered_graph(G_filtered_dir, G_filtered_undir, metric_spec):
    """中觀指標已固定排除 0-Degree，因此只依 graph_mode 選 filtered graph。"""
    graph_mode = metric_spec.get("graph_mode")
    if graph_mode == "directed":
        return G_filtered_dir
    if graph_mode == "undirected":
        return G_filtered_undir

    raise ValueError(f"Unsupported filtered graph mode: {graph_mode}")


def get_weight_argument(metric_spec, path_metric=False):
    """將 weight_strategy 轉成 NetworkX 可用的 weight 參數。

    path_metric=True 用於 shortest path 類指標，例如 Betweenness Centrality。
    若未來啟用 reciprocal_weight，shortest path 需要使用距離成本，而不是強度值，
    因此會回傳 inverse_weight_distance。
    """
    weight_strategy = metric_spec.get("weight_strategy")

    if weight_strategy is None:
        return None
    if weight_strategy == "edge_weight":
        return "weight"
    if weight_strategy == "reciprocal_weight":
        return "inverse_weight_distance" if path_metric else "reciprocal_weight"

    raise ValueError(f"Unsupported weight_strategy: {weight_strategy}")


def graph_name_from_spec(metric_spec):
    """回傳規格表對應的圖名稱，供文件或除錯訊息使用。"""
    graph_mode = metric_spec.get("graph_mode")
    zero_degree_scope = metric_spec.get("zero_degree_scope")

    if zero_degree_scope == "full" and graph_mode == "directed":
        return "G_full_dir"
    if zero_degree_scope == "full" and graph_mode == "undirected":
        return "G_full_undir"
    if zero_degree_scope == "filtered" and graph_mode == "directed":
        return "G_filtered_dir"
    if zero_degree_scope == "filtered" and graph_mode == "undirected":
        return "G_filtered_undir"
    return "N/A"




def write_config_to_json(network_config):
    config_path = Path(network_config.__file__)
    with open(config_path, "r", encoding="utf-8") as f:
        raw_code = f.read()

    output_path = network_config.PARAMETER_PATH
    output_path.parent.mkdir(parents=True, exist_ok=True)

    payload = {
        "meta": {
            "config_filename": config_path.name,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "source": "network_config"
        },
        "paths": {
            "OUTPUT_DIR": str(network_config.DATA_OUTPUT_DIR),
            "SOURCE_DATA_DIR": str(network_config.SOURCE_DATA_DIR),
            "MASTER_LIST_PATH": str(network_config.MASTER_LIST_PATH),
            "EDGE_LIST_PATH": str(network_config.EDGE_LIST_PATH),
            "RECIP_MATRIX_PATH": str(network_config.RECIP_MATRIX_PATH),
            "ZERO_DEGREE_PATH": str(network_config.ZERO_DEGREE_PATH),
            "COMMUNITY_MASTER_PATH": str(network_config.COMMUNITY_MASTER_PATH),
        },
        "parameters": {
            "TOTAL_INFLUENCERS": network_config.TOTAL_INFLUENCERS,
            "RANDOM_SEED": network_config.RANDOM_SEED,
            "COMMUNITY_LIMIT": network_config.COMMUNITY_LIMIT,
            "LOUVAIN_RESOLUTION": network_config.LOUVAIN_RESOLUTION,
            "LOUVAIN_SEED": network_config.LOUVAIN_SEED,
            "WALKTRAP_USE_WEIGHT": network_config.WALKTRAP_USE_WEIGHT,
            "USE_TEST_OUTPUT": network_config.USE_TEST_OUTPUT,
        },
        "sna": {
            "micro": network_config.MICRO_SNA_METRIC_SPECS,
            "macro": network_config.MACRO_SNA_METRIC_SPECS,
            "meso": network_config.MESO_SNA_METRIC_SPECS,
        },
        "community": {
            "WALKTRAP_STEPS": network_config.WALKTRAP_STEPS,
            "LOUVAIN_WEIGHT": network_config.LOUVAIN_WEIGHT,
            "GREEDY_WEIGHT": network_config.GREEDY_WEIGHT,
        },
        "visualization": {
            "SPRING_LAYOUT_K": network_config.SPRING_LAYOUT_K,
            "SPRING_LAYOUT_ITERATIONS": network_config.SPRING_LAYOUT_ITERATIONS,
            "SPRING_LAYOUT_SEED": network_config.SPRING_LAYOUT_SEED,
            "EDGE_WEIGHT_MUTUAL": network_config.EDGE_WEIGHT_MUTUAL,
            "EDGE_WEIGHT_SINGLE": network_config.EDGE_WEIGHT_SINGLE,
        },
    }

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=4)
