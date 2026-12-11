# Taiwan Influencer Following Network Data Flow

```mermaid
flowchart TD
    A["data_input/Aisa200_ig.csv<br/>master list"]
    B["data_input/following_list/top200/*.csv<br/>203 份 Following 原始資料"]
    C["01_make_edge_list.py<br/>清理 ID、圈內比對、去除 self-loop 與重複 edge"]
    D["01_make_edge_list_result/<br/>username_edge_list.csv<br/>username_total_following.csv"]
    E["02_matrix_engine.py<br/>建立 full/filtered × directed/undirected graph"]
    F["微觀 SNA<br/>Degree、In/Out Degree、Mutual、Influence、<br/>Betweenness、Eigenvector、Clustering、Coreness"]
    G["宏觀 SNA<br/>Density、Reciprocity、Transitivity、<br/>Clustering、Assortativity、Core-periphery"]
    H["02_matrix_engine_result/<br/>adjacency、reciprocity、metrics、<br/>zero_degree、global_stats"]
    I["03_community_compute.py<br/>Walktrap、Louvain、Greedy"]
    J["中觀 SNA<br/>Cluster Density、Inter-cluster Density、<br/>Within-module Degree、Participation"]
    K["03_community_compute_result/<br/>community_master.json<br/>parameter.json"]
    L["04_visual_generator.py<br/>整合指標、分群與視覺化"]
    M["04_visual_generator_result/<br/>三種演算法的 CSV、JSON、PNG<br/>network_summary.json"]

    A --> C
    B --> C
    C --> D
    A --> E
    D --> E
    E --> F
    E --> G
    F --> H
    G --> H
    D --> I
    H --> I
    I --> J
    J --> K
    H --> L
    K --> L
    L --> M
```

## 依賴順序

| 階段 | 讀取 | 產出 | 下游使用者 |
|---|---|---|---|
| 01 | master list、Following CSV | edge list、Following 統計 | 02、03 |
| 02 | master list、01 結果 | 矩陣、micro/macro SNA、0-Degree | 03、04 |
| 03 | 01 edge、02 reciprocity/0-Degree | 社群與 meso SNA、參數快照 | 04 |
| 04 | 02 與 03 結果 | 分群 CSV、web JSON、PNG、摘要 | 最終使用者 |

## Graph 版本

第 02 階段只建一次基礎 edge list，再衍生四種 graph：

```text
G_full_dir ──轉無向──> G_full_undir
    │
    └─移除 0-Degree──> G_filtered_dir ──轉無向──> G_filtered_undir
```

每個 SNA 指標依 `code/src/02_1_network_config.py` 選用其中一種，避免在不同模組各自重建而產生不一致。

