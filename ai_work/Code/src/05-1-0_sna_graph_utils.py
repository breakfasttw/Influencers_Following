"""
程式目的：
    將 05-1-1_network_config.py 中的 SNA 指標規格表轉換成實際使用的 graph
    與 NetworkX weight 參數，讓各個指標不用重複撰寫 full/filtered、
    directed/undirected 的判斷邏輯。

需要的 input 產物：
    - GraphBundle，或一組 filtered directed / undirected graph
    - 單一 SNA 指標的 spec dictionary

會 output 的產物：
    本檔不直接輸出檔案；只回傳 graph 或 weight 參數。
"""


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
