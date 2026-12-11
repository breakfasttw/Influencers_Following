# data_output 檔案與欄位說明

## 01_make_edge_list_result

### username_edge_list.csv

| 欄位 | 說明 |
|---|---|
| `source` | 主動追蹤者，graph edge 起點 |
| `target` | 被追蹤者，graph edge 終點 |

### username_total_following.csv

| 欄位 | 說明 |
|---|---|
| `source` | 網紅名稱 |
| `distinct_following` | Following CSV 中唯一 `ig_user_id` 數量 |
| `origin_following` | 原始 Following 列數 |

## 02_matrix_engine_result

### influencer_adjacency_matrix.csv

row 是 source、column 是 target；值 1 表示 row 追蹤 column，0 表示沒有該方向 edge。

### influencer_reciprocity_matrix.csv

值 0 表示兩者無關係，1 表示單向追蹤，2 表示互追。此矩陣同時供社群加權及視覺化使用。

### network_metrics_report.csv

每列是一個網紅，包含 master list 屬性、Following 統計與微觀 SNA 指標。主要欄位包括：

- `Person_Name`, `IG_URL`, `Posts`, `Followers`, `Following`, `Category`
- `In_Degree (被追蹤數)`, `Out_Degree (主動追蹤數)`, `Degree (度數)`
- `Mutual_Follow (互追數)`, `Network_Influence_Score`
- `Betweenness_Centrality`, `Eigenvector_Centrality`
- `Local_Clustering_Coefficient`, `Core-periphery_Coreness`
- `distinct_following`, `origin_following`

### zero_degree.json

完整 graph 中 Degree 為 0 的 node 名稱陣列。

### global_stats_temp.json

儲存宏觀 SNA 指標，供第 04 階段整合進 `network_summary.json`。

## 03_community_compute_result

### community_master.json

頂層 key 為 `Walktrap`、`Louvain`、`Greedy`。每種演算法包含社群 membership、modularity、演算法參數、群組層級密度及節點層級中觀指標。

### parameter.json

執行快照，包含資料路徑、社群參數、visualization 參數，以及 micro／meso／macro 各指標的 graph mode、zero-degree scope、weight strategy。

## 04_visual_generator_result

### community_grouping_report_final_*.csv

每列對應一個社群，包含社群代號、人數、群內領袖與成員資訊，另納入 0-Degree 節點資訊。

### nodes_edges_*.json

`nodes` 包含節點身分、社群、微觀與中觀 SNA；`links` 包含 source、target、weight 與單向／互追類型。可直接供前端網絡圖使用。

### social_network_graph_weighted_*.png

依社群著色的 300 DPI 加權網絡圖。

### network_summary.json

整合宏觀 SNA，並列出各演算法的 modularity、社群數量、群組大小、群內密度及群間密度。

