# Taiwan Influencer Following Network Data Flow

## Mermaid Flow

```mermaid
flowchart TD
    A["Aisa200_ig.csv<br/>Top 200 master list<br/>欄位: person_name, ig_id, ig_url, posts, Followers, Following, category"]
    B["ignore/following_list/top200/*.csv<br/>每位網紅的 IG following 清單<br/>檔名: {ig_id}-Following.csv<br/>讀取欄位: username, ig_user_id"]

    C["02-1_make_edge_list.py<br/>建立圈內追蹤邊清單"]
    C1["清理參數 / 規則<br/>ig_id: strip + lower<br/>person_name: 空白/逗號轉 -<br/>只保留 target 也在 Top 200 名單內<br/>排除自己追蹤自己<br/>drop_duplicates"]
    D["Output/username_edge_list.csv<br/>欄位: source, target<br/>有向邊: source follows target"]
    E["Output/username_total_following.csv<br/>欄位: source, distinct_following, origin_following<br/>統計原始 following 數與去重 ig_user_id 數"]

    F["config.py<br/>共用設定<br/>INPUT_DIR=Output<br/>MASTER_LIST_PATH=Aisa200_ig.csv<br/>EDGE_LIST_PATH=Output/username_edge_list.csv<br/>TOTAL_FOLLOWING_PATH=Output/username_total_following.csv<br/>RECIP_MATRIX_PATH=Output/influencer_reciprocity_matrix.csv<br/>RANDOM_SEED=42<br/>CUSTOM_COLORS / FONT_SETTING"]

    G["05-1_matrix_engine.py<br/>建圖、矩陣、微觀與宏觀 SNA 指標"]
    G1["建圖<br/>G_full_dir=DiGraph(edge list + all Top 200 nodes)<br/>G_full_undir=G_full_dir.to_undirected()<br/>zero_degree_nodes: degree=0<br/>G_filtered_dir=移除 zero-degree<br/>G_filtered_undir=G_filtered_dir.to_undirected()"]
    G2["微觀指標<br/>N 不排除 0-degree:<br/>In_Degree, Out_Degree, Mutual_Follow,<br/>Network_Influence_Score=in_degree/(n-1)<br/><br/>Y 排除 0-degree:<br/>Betweenness: 目前用 G_filtered_dir<br/>Eigenvector: 目前用 G_filtered_dir 的弱連通分量<br/>Local Clustering: 目前用 G_filtered_dir<br/>Core-periphery Coreness: 用 G_filtered_undir"]
    G3["宏觀指標<br/>Density: G_full_dir<br/>Density_0: G_filtered_dir<br/>Reciprocity: G_filtered_dir<br/>Transitivity: G_filtered_dir<br/>Avg Clustering: G_filtered_dir<br/>Assortativity: G_filtered_dir<br/>Core-periphery Structure Fit: core nodes subgraph density"]
    H["Output/influencer_adjacency_matrix.csv<br/>Top 200 x Top 200 有向 adjacency matrix"]
    I["Output/influencer_reciprocity_matrix.csv<br/>0=無邊, 1=單向追蹤, 2=雙向互追<br/>方向仍保留在列/欄位置"]
    J["Output/network_metrics_report.csv<br/>每位網紅屬性 + 微觀 SNA 指標 + distinct_following"]
    K["Output/zero_degree.json<br/>完全沒有圈內連結的孤島節點"]
    L["Output/global_stats_temp.json<br/>宏觀 SNA 指標暫存"]

    M["05-3_community_compute.py<br/>社群偵測與中觀 SNA 指標"]
    M1["載入資料<br/>username_edge_list.csv<br/>influencer_reciprocity_matrix.csv<br/>zero_degree.json"]
    M2["社群偵測圖<br/>G_filtered_dir: 有向、移除 zero-degree<br/>G_filtered_undir: 無向<br/>igraph Graph: 無向，edge weight=2 互追 / 1 單向"]
    M3["社群演算法與參數<br/>Walktrap: igraph community_walktrap(weights='weight', steps=4)<br/>Louvain: nx louvain_communities(G_filtered_undir, weight=None, resolution=1.0)<br/>Greedy: nx greedy_modularity_communities(G_filtered_undir, weight=None)<br/>社群數限制: 保留前 12 大群，其餘合併為第 13 群"]
    M4["中觀指標<br/>Cluster_Density: 目前用 G_filtered_dir subgraph density<br/>Inter_cluster_Edge_Density: 目前用 G_filtered_dir edge_boundary<br/>Within_module_Degree: 群內轉無向後 degree z-score<br/>Participation_Coefficient: 目前基於 G_filtered_dir degree / all_neighbors<br/>zero-degree 補 0"]
    N["Output/community_master.json<br/>三種演算法的 membership、modularity Q、params、cluster metrics、node meso metrics"]

    O["05-4_visual_generator.py<br/>輸出社群報表、網絡圖、前端 JSON、總表"]
    O1["視覺化參數<br/>spring_layout(k=0.7, iterations=500, seed=42, weight='weight')<br/>node size = In_Degree * 45 + 250<br/>edge weight: mutual=2, single=1<br/>label: In_Degree > 3<br/>PNG dpi=300"]
    O2["每個演算法輸出資料夾與 suffix<br/>Output/Walktrap/*_wt<br/>Output/Louvain/*_lv<br/>Output/Greedy/*_gd"]
    P["Output/{Algorithm}/community_grouping_report_final_{suffix}.csv<br/>社群 A-M、成員數、核心領袖、所有成員<br/>另列 0-Degree 孤島"]
    Q["Output/{Algorithm}/social_network_graph_weighted_{suffix}.png<br/>社群追蹤網絡圖"]
    R["Output/{Algorithm}/nodes_edges_{suffix}.json<br/>前端互動網絡用 nodes + links<br/>含微觀與中觀 SNA 指標"]
    S["Output/network_summary.json<br/>宏觀指標 + 各演算法 group count/size/Q/cluster density/inter-cluster density"]

    A --> C
    B --> C
    C --> C1
    C1 --> D
    C1 --> E
    F --> G
    A --> G
    D --> G
    E --> G
    G --> G1
    G1 --> G2
    G1 --> G3
    G --> H
    G --> I
    G --> J
    G --> K
    G --> L
    F --> M
    D --> M
    I --> M
    K --> M
    M --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M --> N
    F --> O
    J --> O
    I --> O
    L --> O
    N --> O
    O --> O1
    O --> O2
    O2 --> P
    O2 --> Q
    O2 --> R
    O --> S
```

## Quick Notes

- 主流程順序是 `02-1_make_edge_list.py` -> `05-1_matrix_engine.py` -> `05-3_community_compute.py` -> `05-4_visual_generator.py`。
- `02-1_make_edge_list.py` 不引用 `config.py`，路徑寫在檔案內；`05-*` 三支主要透過 `config.py` 共用路徑、顏色、字型等設定。
- 目前資料的核心邊定義是「有向追蹤」：`source` 追蹤 `target`。
- 老師提到的「一些 SNA 中心性指標需要從有向改為無向」，最直接需要檢查的是 `05-1_matrix_engine.py` 裡目前用 `G_filtered_dir` 計算的 `Betweenness_Centrality`、`Eigenvector_Centrality`、`Local_Clustering_Coefficient`；它們旁邊已經有可用的 `G_filtered_undir`。
- `05-3_community_compute.py` 的三個社群演算法本身大多已用無向圖做分群；但中觀指標仍混用有向與無向，之後調參或改有無向時要一起確認定義。
