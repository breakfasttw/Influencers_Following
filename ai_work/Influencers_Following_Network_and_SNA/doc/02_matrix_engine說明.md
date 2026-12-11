# 02_matrix_engine.py 說明

## 目的

從 edge list 建立 graph，產製 adjacency／reciprocity matrix，計算節點層級（micro）及整體網絡層級（macro）SNA 指標。

## 輸入

- `data_input/Aisa200_ig.csv`
- `data_output/01_make_edge_list_result/username_edge_list.csv`
- `data_output/01_make_edge_list_result/username_total_following.csv`

## 建圖方式

程式同時保存四種圖：

- `G_full_dir`：包含 master list 所有節點的有向圖。
- `G_full_undir`：完整有向圖轉成的無向圖。
- `G_filtered_dir`：從完整有向圖移除 Degree 為 0 的節點。
- `G_filtered_undir`：排除 0-Degree 後的無向圖。

master list 會先以清理後的 `person_name` 去重，以維持 node list 唯一。本資料最後形成 200 個節點。

## 指標

微觀指標包含 Degree、In Degree、Out Degree、Mutual Follow、Network Influence Score、Betweenness、Eigenvector、Local Clustering、Coreness。宏觀指標包含兩種 Density、Reciprocity、Transitivity、Average Clustering、Assortativity 與 Core-periphery Structure Fit。

各指標使用哪一種 graph、是否排除 0-Degree、是否加權，集中定義在 `code/src/02_1_network_config.py`。完整公式見 [SNA_metrics_guide.md](SNA_metrics_guide.md)。

## 矩陣

- adjacency matrix：有向圖相鄰矩陣，row node 指向 column node 時為 1。
- reciprocity matrix：0 表示無關係，1 表示單向追蹤，2 表示互追。

## 輸出

輸出至 `data_output/02_matrix_engine_result/`：

- `influencer_adjacency_matrix.csv`
- `influencer_reciprocity_matrix.csv`
- `network_metrics_report.csv`
- `zero_degree.json`
- `global_stats_temp.json`

