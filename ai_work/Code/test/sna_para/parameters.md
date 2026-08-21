```json
MICRO_SNA_METRIC_SPECS = {
    "In_Degree": {
        "graph_mode": "directed",
        "zero_degree_scope": "full",
        "weight_strategy": None,
        "adjustment_note": "不建議改成 undirected；In_Degree 本身是有向網絡概念。",
    },
    "Out_Degree": {
        "graph_mode": "directed",
        "zero_degree_scope": "full",
        "weight_strategy": None,
        "adjustment_note": "不建議改成 undirected；Out_Degree 本身是有向網絡概念。",
    },
    "Mutual_Follow": {
        "graph_mode": "directed",
        "zero_degree_scope": "full",
        "weight_strategy": None,
        "adjustment_note": "建議維持 directed/full；此指標檢查 u->v 與 v->u 是否同時存在。",
    },
    "Network_Influence_Score": {
        "graph_mode": "directed",
        "zero_degree_scope": "full",
        "weight_strategy": None,
        "adjustment_note": "建議維持 directed/full；公式依賴 In_Degree / (N-1)。",
    },
    "Betweenness_Centrality": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "老師若要求中心性改無向，優先將 graph_mode 改成 undirected。",
    },
    "Eigenvector_Centrality": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "老師若要求中心性改無向，優先將 graph_mode 改成 undirected。",
    },
    "Local_Clustering_Coefficient": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "可改 undirected；須在報告中說明是否將方向視為一般連結。",
    },
    "Core-periphery_Coreness": {
        "graph_mode": "undirected",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "建議維持 undirected/filtered；core_number 通常以無向圖較合理。",
    },
}

MACRO_SNA_METRIC_SPECS = {
    "Density": {
        "graph_mode": "directed",
        "zero_degree_scope": "full",
        "weight_strategy": None,
        "adjustment_note": "建議維持 directed/full，對應完整母體密度。",
    },
    "Density_0": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "建議維持 directed/filtered，對應排除孤島後密度。",
    },
    "Reciprocity": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "不建議改 undirected；互惠率是有向網絡概念。",
    },
    "Transitivity": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "可改 undirected，但需說明三角閉合是否忽略追蹤方向。",
    },
    "Avg_Clustering": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "可改 undirected，但需說明朋友圈密度是否忽略追蹤方向。",
    },
    "Assortativity": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "可改 undirected；需確認老師要比較有向 degree 還是一般 degree。",
    },
    "Core-periphery_Structure_Fit": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "舊版核心節點由 undirected coreness 決定，但核心子圖 density 用 directed。",
    },
}

MESO_SNA_METRIC_SPECS = {
    "Cluster_Density": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "建議維持 filtered；是否 directed 視群內關係是否要保留追蹤方向。",
    },
    "Inter_cluster_Edge_Density": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "建議維持 directed/filtered，因為群間追蹤方向可代表流向。",
    },
    "Within_module_Degree": {
        "graph_mode": "undirected",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "建議維持 undirected/filtered；舊版以群內無向 degree 計算 z-score。",
    },
    "Participation_Coefficient": {
        "graph_mode": "directed",
        "zero_degree_scope": "filtered",
        "weight_strategy": None,
        "adjustment_note": "若改 undirected，需說明跨群參與係數是否忽略追蹤方向。",
    },
}


```
