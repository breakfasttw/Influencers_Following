# Directed 與 undirected graph 差異

## 設定位置

`code/src/02_1_network_config.py` 有三份指標規格表：

- `MICRO_SNA_METRIC_SPECS`
- `MESO_SNA_METRIC_SPECS`
- `MACRO_SNA_METRIC_SPECS`

每個指標可設定：

```python
{
    "graph_mode": "directed",       # 或 "undirected"
    "zero_degree_scope": "filtered", # 或 "full"
    "weight_strategy": None,
}
```

修改後須從第 02 階段開始重新執行；第 03 與第 04 階段會使用新結果。第 03 階段產生的 `parameter.json` 可用來確認實際設定。

## 結構差異

在 directed graph 中，`A -> B` 與 `B -> A` 是不同 edge；在 undirected graph 中，只要任一方向存在，就形成 `A -- B`。因此轉為無向圖後：

- 單向與雙向追蹤在拓樸上都只算一組相連關係。
- 無法區分被追蹤與主動追蹤。
- 路徑可沿兩個方向行走，可達性通常提高。
- edge 數與 density 的分母定義也會改變。

## 對指標的影響

| 指標類型 | directed 的解讀 | undirected 的解讀 | 建議 |
|---|---|---|---|
| In/Out Degree | 分別代表被追蹤與主動追蹤 | 失去入／出方向 | 維持 directed |
| Degree | 入度與出度總和；互追可能貢獻兩條方向 | 不重複計算兩人間連結 | 依研究問題切換 |
| Mutual Follow | 必須同時存在兩個方向 | 無法判定互追 | 維持 directed |
| Reciprocity | 衡量雙向 edge 比例 | 無向圖不具相同意義 | 維持 directed |
| Betweenness | 只有沿 edge 方向可走的最短路徑 | 任一相連方向皆可走 | 可切換，但不可直接混比 |
| Eigenvector | 方向會影響重要性傳遞 | 只看相連重要節點 | 可切換，解讀需明示 |
| Clustering／Transitivity | 三角形需考慮方向 | 只看三點是否相連 | 可切換，數值通常不同 |
| Density | 可能 edge 分母為 `N(N-1)` | 可能 edge 分母為 `N(N-1)/2` | 報告必須註明模式 |
| Coreness | 有向 core 定義較複雜 | 一般 k-core | 本專案預設 undirected |
| Within-module Degree | 可區分群內流入／流出 | 衡量一般群內連結 | 本專案預設 undirected |

## 社群偵測

本專案依既有演算法，把排除 0-Degree 後的網絡轉成無向圖再執行三種社群偵測。這部分不是由各 SNA 指標的 `graph_mode` 切換：

- Walktrap：無向 igraph，互追權重 2、單向權重 1。
- Louvain：無向 NetworkX graph，預設不加權。
- Greedy：無向 NetworkX graph，預設不加權。

若要把社群演算法本身改成有向版本，將屬於演算法變更，不是單純切換現有參數。

