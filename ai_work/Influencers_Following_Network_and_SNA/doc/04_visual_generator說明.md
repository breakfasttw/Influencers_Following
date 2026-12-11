# 04_visual_generator.py 說明

## 目的

整合節點 SNA、reciprocity matrix、社群結果與宏觀統計，為三種社群演算法輸出分群表、網絡圖、web JSON 與整體摘要。

## 輸入

- `data_output/02_matrix_engine_result/network_metrics_report.csv`
- `data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv`
- `data_output/02_matrix_engine_result/global_stats_temp.json`
- `data_output/03_community_compute_result/community_master.json`

## 視覺化規則

- layout：NetworkX spring layout。
- `k=0.7`、`iterations=500`、`seed=42`。
- node size：`In_Degree * 45 + 250`。
- 只有 `In_Degree > 3` 的節點顯示標籤。
- 互追 edge weight 為 2，單向 edge weight 為 1。
- PNG 解析度為 300 DPI。
- 顏色、字型與其他參數定義於 `code/src/02_1_network_config.py`。

## 每種演算法的輸出

各自存放於 `data_output/04_visual_generator_result/{Walktrap|Louvain|Greedy}/`：

- `community_grouping_report_final_*.csv`：社群、節點數、群內領袖與成員清單。
- `nodes_edges_*.json`：前端可使用的 nodes/links，包含節點微觀與中觀指標。
- `social_network_graph_weighted_*.png`：加權社群網絡圖。

根目錄另輸出 `network_summary.json`，整合宏觀統計與各演算法的群組數、大小、modularity、群內及群間密度。

## 字型提醒

Matplotlib 會依執行環境搜尋 `Iansui`、`Microsoft JhengHei`、`Arial Unicode MS`、`sans-serif`。如果資料包含系統字型沒有的韓文字形，會出現 glyph warning，但不會中止 PNG 輸出。

