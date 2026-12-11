# SNA 指標大全

本文件對應 `code/src/02_1_network_config.py` 中的三個規格表：

- `MICRO_SNA_METRIC_SPECS`
- `MESO_SNA_METRIC_SPECS`
- `MACRO_SNA_METRIC_SPECS`

欄位中的 `full` 代表不排除 0-Degree，`filtered` 代表排除 0-Degree。
目前 `weight_strategy=None` 代表不加權，維持原始版本做法。

## MICRO：節點層級指標

| 指標英文 | 指標中文 | 分析單位 | 意義 | 數值範圍與解讀 | 是否排除 0-Degree | 使用圖 | 有向 / 無向 | 是否加權 | 工具 / 函式 | 公式或計算規則 |
|---|---|---|---|---|---|---|---|---|---|---|
| `In_Degree` | 被追蹤數 / 入度 | Node | 一個網紅被 Top 200 圈內其他網紅追蹤的數量 | 0 到 N-1；越高代表越受圈內注意 | 否 | `G_full_dir` | directed | 否 | NetworkX | `G_full_dir.in_degree()` |
| `Out_Degree` | 主動追蹤數 / 出度 | Node | 一個網紅主動追蹤 Top 200 圈內其他網紅的數量 | 0 到 N-1；越高代表越主動連結圈內其他人 | 否 | `G_full_dir` | directed | 否 | NetworkX | `G_full_dir.out_degree()` |
| `Degree` | 度數 | Node | 節點相連 edge 數；有向圖為入度與出度總和，無向圖為相鄰節點數 | 非負整數；切換 graph mode 後定義與數值可能不同 | 否 | 由設定決定 | directed / undirected | 否 | NetworkX | `graph.degree()` |
| `Mutual_Follow` | 互追數 | Node | 一個網紅與多少圈內網紅互相追蹤 | 0 到 N-1；越高代表雙向關係越多 | 否 | `G_full_dir` | directed | 否 | 自寫公式 | 若 `u->v` 且 `v->u`，則 `u` 的 mutual 加 1 |
| `Network_Influence_Score` | 被追蹤比例 | Node | 被圈內其他網紅追蹤的比例 | 0 到 1；越接近 1 代表越受圈內歡迎 | 否 | `G_full_dir` | directed | 否 | 自寫公式 | `In_Degree / (N - 1)` |
| `Betweenness_Centrality` | 中介中心性 / 橋梁中心性 | Node | 衡量一個節點出現在多少最短路徑上，代表資訊或連結橋梁程度 | 通常 0 到 1；越高代表越可能是橋梁節點 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.betweenness_centrality(graph, weight=None)` |
| `Eigenvector_Centrality` | 特徵向量中心性 | Node | 不只看連結數，也看連到的對象是否重要 | 相對值；越高代表越接近高影響力節點 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | 依 component 執行 `nx.eigenvector_centrality_numpy()`，失敗時 fallback 到 `nx.eigenvector_centrality()` |
| `Local_Clustering_Coefficient` | 局部聚集係數 | Node | 一個節點的朋友之間是否也互相連結，代表朋友圈緊密度 | 0 到 1；0=朋友彼此不認識，1=朋友完全互相連結 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.clustering(graph, weight=None)` |
| `Core-periphery_Coreness` | 核心度 | Node | 節點在核心-邊陲結構中的核心程度 | 非負整數；越高代表越接近核心 | 是 | `G_filtered_undir` | undirected | 否 | NetworkX | `nx.core_number(G_filtered_undir)` |

## MESO：社群層級與社群內節點指標

| 指標英文 | 指標中文 | 分析單位 | 意義 | 數值範圍與解讀 | 是否排除 0-Degree | 使用圖 | 有向 / 無向 | 是否加權 | 工具 / 函式 | 公式或計算規則 |
|---|---|---|---|---|---|---|---|---|---|---|
| `Within_module_Degree` | 群內度數 | Node | 節點在自己社群內的連結強度相對位置 | z-score；越高代表越是群內核心 | 是 | `G_filtered_undir` | undirected | 否 | NetworkX + NumPy | 群內 degree 的 z-score：`(node_degree - mean_degree) / std_degree` |
| `Participation_Coefficient` | 跨群參與係數 | Node | 節點的連結是否分散在多個社群 | 0 到 1；0=只連在本群，越接近 1=平均分布在多群 | 是 | `G_filtered_dir` | directed | 否 | NetworkX + 自寫公式 | `P = 1 - sum((k_i_group / k_i_total)^2)` |
| `Cluster_Density` | 群內密度 | Cluster | 某個社群內部連結緊密程度 | 0 到 1；越高代表群內互動越強 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.density(G_filtered_dir.subgraph(members))` |
| `Inter_cluster_Edge_Density` | 群間連結密度 | Cluster Pair | 兩個不同社群之間的連結強度 | 0 到 1；越高代表兩群互動越強 | 是 | `G_filtered_dir` | directed | 否 | NetworkX + 自寫公式 | `edge_boundary(group_a, group_b) / (len(group_a) * len(group_b))` |

## MACRO：整體網絡指標

| 指標英文 | 指標中文 | 分析單位 | 意義 | 數值範圍與解讀 | 是否排除 0-Degree | 使用圖 | 有向 / 無向 | 是否加權 | 工具 / 函式 | 公式或計算規則 |
|---|---|---|---|---|---|---|---|---|---|---|
| `Density` | 網絡密度 | Network | Top 200 完整母體中的實際連結比例 | 0 到 1；越高代表整體越緊密 | 否 | `G_full_dir` | directed | 否 | NetworkX | `nx.density(G_full_dir)` |
| `Density_0` | 排除孤島後網絡密度 | Network | 排除 0-Degree 後的實際連結比例 | 0 到 1；越高代表活躍節點之間越緊密 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.density(G_filtered_dir)` |
| `Reciprocity` | 互惠率 | Network | 有向網絡中，雙向追蹤關係占所有追蹤關係的程度 | 0 到 1；越高代表互追越普遍 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.reciprocity(G_filtered_dir)` |
| `Transitivity` | 傳遞性 | Network | 整體三角閉合程度，衡量朋友的朋友是否也互相連結 | 0 到 1；越高代表三角閉合越多 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.transitivity(G_filtered_dir)` |
| `Avg_Clustering` | 平均聚集係數 | Network | 所有節點局部聚集係數的平均 | 0 到 1；越高代表整體朋友圈越緊密 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.average_clustering(G_filtered_dir, weight=None)` |
| `Assortativity` | 同質性係數 | Network | 連結兩端節點的 degree 是否相似 | -1 到 1；越高代表高 degree 傾向連高 degree | 是 | `G_filtered_dir` | directed | 否 | NetworkX | `nx.degree_assortativity_coefficient(G_filtered_dir)` |
| `Core-periphery_Structure_Fit` | 核心邊陲結構適配度 | Network | 核心節點子圖的密度，用來近似核心結構是否緊密 | 0 到 1；越高代表核心群更緊密 | 是 | `G_filtered_dir` | directed | 否 | NetworkX | 先用 `nx.core_number(G_filtered_undir)` 找最高 core，再算核心節點子圖 `nx.density()` |

## 加權策略說明

| weight_strategy | 意義 | 目前預設使用狀態 | 備註 |
|---|---|---|---|
| `None` | 不加權 | 目前所有 SNA 指標預設 | 對應舊版程式碼，最適合做重構驗證 |
| `edge_weight` | 使用 graph edge attribute `weight` | 尚未啟用 | 適合已經在 graph edge 上存好一般權重時使用 |
| `reciprocal_weight` | 使用互追強度權重 | 尚未啟用於 SNA 指標；Walktrap 社群偵測使用類似邏輯 | 若用在 Betweenness 這種 shortest path 指標，強度權重需要轉成距離成本，也就是 `inverse_weight_distance` |

graph mode 的切換方式與解讀差異，請見 [directed與undirected差異.md](directed與undirected差異.md)。

