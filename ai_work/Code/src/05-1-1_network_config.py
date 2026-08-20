"""
程式目的：
    集中管理重構版 05-1、05-3、05-4 共用的路徑、SNA 指標計算規格、
    社群演算法參數與視覺化參數。

需要的 input 產物：
    - Aisa200_ig.csv
    - Output/username_edge_list.csv
    - Output/username_total_following.csv
    - Output/influencer_reciprocity_matrix.csv
    - Output/zero_degree.json
    - Output/community_master.json

會 output 的產物：
    本檔不直接輸出檔案；其他入口程式會引用這裡的設定，並維持原本
    Output 檔名與格式。

使用提醒：
    預設路徑仍指向專案原本的 Output。若要測試重構版產物，可以將
    USE_TEST_OUTPUT 設為 True，輸出會集中到 ai_work/Code/test/sna_para。
"""

from pathlib import Path


# ============================================================
# 0. 根目錄設定
# ============================================================
SRC_DIR = Path(__file__).resolve().parent
CODE_ROOT = SRC_DIR.parent
AI_WORK_ROOT = CODE_ROOT.parent
PROJECT_ROOT = AI_WORK_ROOT.parent

# 若只想在測試資料夾輸出、不覆蓋原本 Output，改成 True。
USE_TEST_OUTPUT = True
TEST_INPUT_DIR = CODE_ROOT / "test"
TEST_OUTPUT_DIR = TEST_INPUT_DIR / "sna_para"


# ============================================================
# 1. input / output 路徑設定
# ============================================================
TOTAL_INFLUENCERS = 200
RANDOM_SEED = 42

OUTPUT_DIR = TEST_OUTPUT_DIR if USE_TEST_OUTPUT else PROJECT_ROOT / "Output"
SOURCE_DATA_DIR = TEST_INPUT_DIR if USE_TEST_OUTPUT else PROJECT_ROOT / "Output"
INPUT_DIR = OUTPUT_DIR

MASTER_LIST_PATH = PROJECT_ROOT / "Aisa200_ig.csv"
EDGE_LIST_PATH = SOURCE_DATA_DIR / "username_edge_list.csv"
TOTAL_FOLLOWING_PATH = SOURCE_DATA_DIR / "username_total_following.csv"
RECIP_MATRIX_PATH = OUTPUT_DIR / "influencer_reciprocity_matrix.csv"

ADJ_MATRIX_PATH = OUTPUT_DIR / "influencer_adjacency_matrix.csv"
NETWORK_METRICS_PATH = OUTPUT_DIR / "network_metrics_report.csv"
ZERO_DEGREE_PATH = OUTPUT_DIR / "zero_degree.json"
GLOBAL_STATS_PATH = OUTPUT_DIR / "global_stats_temp.json"
COMMUNITY_MASTER_PATH = OUTPUT_DIR / "community_master.json"
NETWORK_SUMMARY_PATH = OUTPUT_DIR / "network_summary.json"


# ============================================================
# 2. SNA 指標計算規格表
# ============================================================
# graph_mode:
#   "directed"   = 使用有向圖，保留 source -> target 的追蹤方向。
#   "undirected" = 使用無向圖，只看兩人之間是否有連結。
#   None         = 這個參數不適用，例如手動公式或不直接選圖。
#
# zero_degree_scope:
#   "full"     = 不排除 0-Degree，使用完整 Top 200 母體。
#   "filtered" = 排除 0-Degree 後才計算。
#   None       = 這個參數不適用。
#
# weight_strategy:
#   None                = 不加權，維持舊版預設。
#   "edge_weight"       = 使用 graph edge attribute: weight。
#   "reciprocal_weight" = 使用互追強度權重。若用在 shortest path 類指標
#                         如 Betweenness，需轉成距離成本 inverse_weight_distance。
#
# adjustment_note:
#   紀錄這個指標哪些參數建議維持、哪些可以調整，方便後續 code review。
# ============================================================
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


# ============================================================
# 3. 社群演算法參數
# ============================================================
# 最多保留 12 個主要社群；第 13 群會合併所有較小社群。
COMMUNITY_LIMIT = 12

# Walktrap 使用 igraph；原本設定會使用 edge weight。
WALKTRAP_STEPS = 4
WALKTRAP_USE_WEIGHT = True

# Louvain 使用 NetworkX。
# resolution 會影響社群切分粗細；seed 固定隨機起點，讓分群結果可重現。
# seed=17 來自 seed 0..123 實驗中最高 Modularity 的結果。
LOUVAIN_RESOLUTION = 1.0
LOUVAIN_WEIGHT = None
LOUVAIN_SEED = 17

# Greedy Modularity 原本沒有使用權重。
GREEDY_WEIGHT = None


# ============================================================
# 4. 視覺化參數
# ============================================================
CUSTOM_COLORS = [
    "#45B7D1", "#FFA07A", "#F7DC6F", "#58E751", "#BB8FCE",
    "#FF6B6B", "#5968EE", "#837B4D", "#F7A0C0", "#B5BCB2",
    "#8984CF", "#D9CB9B", "#5F5F5F",
]

FONT_SETTING = ["Iansui", "Microsoft JhengHei", "Arial Unicode MS", "sans-serif"]

# spring_layout 的 k 控制節點間距，iterations 控制佈局收斂次數。
SPRING_LAYOUT_K = 0.7
SPRING_LAYOUT_ITERATIONS = 500
SPRING_LAYOUT_SEED = 42
SPRING_LAYOUT_WEIGHT = "weight"

# 節點大小公式：In_Degree * NODE_SIZE_IN_DEGREE_MULTIPLIER + NODE_SIZE_BASE。
NODE_SIZE_IN_DEGREE_MULTIPLIER = 45
NODE_SIZE_BASE = 250
LABEL_IN_DEGREE_THRESHOLD = 3

# 社群網絡圖與 web JSON 的邊權重：互追=2，單向追蹤=1。
EDGE_WEIGHT_MUTUAL = 2
EDGE_WEIGHT_SINGLE = 1
PNG_DPI = 300

ALGORITHM_SUFFIX = {
    "Walktrap": "_wt",
    "Louvain": "_lv",
    "Greedy": "_gd",
}
