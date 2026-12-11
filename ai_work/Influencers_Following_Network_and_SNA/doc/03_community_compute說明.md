# 03_community_compute.py 說明

## 目的

在排除 0-Degree 節點後的網絡上執行 Walktrap、Louvain 與 Greedy Modularity，並計算中觀層級（meso）SNA 指標。

## 輸入

- `data_output/01_make_edge_list_result/username_edge_list.csv`
- `data_output/02_matrix_engine_result/influencer_reciprocity_matrix.csv`
- `data_output/02_matrix_engine_result/zero_degree.json`

## 社群演算法

### Walktrap

使用 igraph `community_walktrap`，預設 `steps=4`。社群圖為無向圖，edge weight 依 reciprocity matrix 設為互追 2、單向 1。

### Louvain

使用 NetworkX `louvain_communities`。預設 `resolution=1.0`、不加權，固定 `seed=17` 以提高重現性。

### Greedy Modularity

使用 NetworkX `greedy_modularity_communities`，預設不加權。

三種方法都先在排除 0-Degree 後的無向結構上找社群。依既有邏輯最多保留 12 個主要群組，其他較小群組合併到第 13 群。

## 中觀指標

- `Cluster_Density`
- `Inter_cluster_Edge_Density`
- `Within_module_Degree`
- `Participation_Coefficient`

指標的 graph mode 由 `code/src/02_1_network_config.py` 控制，詳見 [SNA_metrics_guide.md](SNA_metrics_guide.md)。

## 輸出

輸出至 `data_output/03_community_compute_result/`：

- `community_master.json`：三種演算法的 membership、modularity、社群指標與節點中觀指標。
- `parameter.json`：執行時的路徑、SNA graph mode、zero-degree scope、權重與社群參數快照。

目前資料的 modularity 約為 Walktrap 0.1469、Louvain 0.1759、Greedy 0.1617。不同套件版本或參數可能產生不同分群。

