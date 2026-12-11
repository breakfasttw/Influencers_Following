# Influencers Following Network and SNA

本專案以網紅的 Instagram Following 資料建立 social network：`source -> target` 表示 source 追蹤 target。流程會先建立 edge list，再建立有向／無向 graph，計算微觀、宏觀與中觀 Social Network Analysis（SNA）指標，執行三種社群偵測演算法，最後輸出資料表、JSON 與網絡圖。

此資料夾是可獨立複製的完整 repo。程式以自身位置尋找 `data_input` 與 `data_output`，不依賴原始專案路徑，也不需要手動修改工作目錄。

## 整體流程

```mermaid
flowchart LR
    A["Aisa200_ig.csv<br/>203 份 Following CSV"] --> B["01_make_edge_list.py<br/>建立圈內追蹤 edge"]
    B --> C["02_matrix_engine.py<br/>建圖、矩陣、微觀與宏觀 SNA"]
    C --> D["03_community_compute.py<br/>社群偵測與中觀 SNA"]
    D --> E["04_visual_generator.py<br/>報表、JSON、PNG 與摘要"]
```

各階段只把源頭資料放在 `data_input`；後續程式直接讀取前一階段的 `data_output`，不重複存放中間資料。

## 資料夾與檔案結構

```text
Influencers_Following_Network_and_SNA/
├─ readme.md
├─ requirements.txt
├─ code/
│  ├─ 01_make_edge_list.py
│  ├─ 02_matrix_engine.py
│  ├─ 03_community_compute.py
│  ├─ 04_visual_generator.py
│  └─ src/
│     ├─ 02_0_sna_graph_utils.py
│     ├─ 02_1_network_config.py
│     ├─ 02_2_graph_builder.py
│     ├─ 02_3_metrics_micro.py
│     ├─ 02_4_metrics_macro.py
│     ├─ 02_5_matrix_exporter.py
│     ├─ 03_1_community_algorithms.py
│     ├─ 03_2_community_metrics.py
│     ├─ 03_3_community_exporter.py
│     ├─ 04_1_community_report_exporter.py
│     ├─ 04_2_network_visualizer.py
│     ├─ 04_3_web_json_exporter.py
│     └─ 04_4_network_summary_exporter.py
├─ data_input/
│  ├─ Aisa200_ig.csv
│  └─ following_list/top200/
│     └─ 203 份原始 *-Following-*.csv
├─ data_output/
│  ├─ 01_make_edge_list_result/
│  │  ├─ username_edge_list.csv
│  │  └─ username_total_following.csv
│  ├─ 02_matrix_engine_result/
│  │  ├─ influencer_adjacency_matrix.csv
│  │  ├─ influencer_reciprocity_matrix.csv
│  │  ├─ network_metrics_report.csv
│  │  ├─ zero_degree.json
│  │  └─ global_stats_temp.json
│  ├─ 03_community_compute_result/
│  │  ├─ community_master.json
│  │  └─ parameter.json
│  └─ 04_visual_generator_result/
│     ├─ network_summary.json
│     ├─ Walktrap/
│     │  ├─ community_grouping_report_final_wt.csv
│     │  ├─ nodes_edges_wt.json
│     │  └─ social_network_graph_weighted_wt.png
│     ├─ Louvain/
│     │  ├─ community_grouping_report_final_lv.csv
│     │  ├─ nodes_edges_lv.json
│     │  └─ social_network_graph_weighted_lv.png
│     └─ Greedy/
│        ├─ community_grouping_report_final_gd.csv
│        ├─ nodes_edges_gd.json
│        └─ social_network_graph_weighted_gd.png
└─ doc/
   ├─ data_create_flow.md
   ├─ SNA_metrics_guide.md
   ├─ 01_make_edge_list說明.md
   ├─ 02_matrix_engine說明.md
   ├─ 03_community_compute說明.md
   ├─ 04_visual_generator說明.md
   ├─ directed與undirected差異.md
   └─ data_output欄位說明.md
```

## 安裝與執行

建議使用 Python 3.12，先建立並啟用虛擬環境，再於專案根目錄安裝依賴：

```bash
python -m pip install -r requirements.txt
```

依下列順序執行，請勿跳過前置階段：

```bash
python code/01_make_edge_list.py
python code/02_matrix_engine.py
python code/03_community_compute.py
python code/04_visual_generator.py
```

程式使用 `Path(__file__).resolve()` 推導專案根目錄，因此也可以從其他工作目錄以完整路徑執行。

## 四個階段做什麼

1. `01_make_edge_list.py`：將各網紅的 Following 清單和 master list 對照，只保留圈內追蹤關係，輸出 edge list 與 Following 數量統計。
2. `02_matrix_engine.py`：建立完整及排除 0-Degree 後的有向／無向圖，輸出 adjacency、reciprocity matrix，以及節點與整體 SNA 指標。
3. `03_community_compute.py`：以 Walktrap、Louvain、Greedy Modularity 偵測社群，計算社群與社群內節點的中觀指標。
4. `04_visual_generator.py`：依三種分群結果輸出分群表、可供前端使用的 nodes/links JSON、300 DPI PNG 網絡圖與總摘要。

細節請見：[01 edge list](doc/01_make_edge_list說明.md)、[02 matrix engine](doc/02_matrix_engine說明.md)、[03 community](doc/03_community_compute說明.md)、[04 visual](doc/04_visual_generator說明.md)。

## 使用的方法

- 建圖：NetworkX `DiGraph` 與由其轉換的無向圖。
- 微觀 SNA：Degree、In/Out Degree、互追數、影響力比例、Betweenness、Eigenvector、Local Clustering、Coreness。
- 宏觀 SNA：Density、排除孤島後 Density、Reciprocity、Transitivity、Average Clustering、Assortativity、Core-periphery Structure Fit。
- 社群偵測：Walktrap、Louvain、Greedy Modularity。
- 中觀 SNA：Cluster Density、Inter-cluster Edge Density、Within-module Degree、Participation Coefficient。
- 視覺化：NetworkX spring layout、Matplotlib、adjustText。

完整指標定義見 [SNA 指標說明](doc/SNA_metrics_guide.md)，資料流見 [資料產製流程](doc/data_create_flow.md)。

## Directed 與 undirected graph

`code/src/02_1_network_config.py` 的三份指標規格表，以每個指標的 `graph_mode` 控制使用 `directed` 或 `undirected` graph。這不是把整個專案一次切成單一模式，而是讓不同指標採用符合定義的圖。

- `directed` 保留 `source -> target` 追蹤方向，可區分入度、出度及互惠。
- `undirected` 只保留兩人是否相連，雙向與單向關係都會成為同一條無向 edge。
- In/Out Degree、Mutual Follow、Reciprocity 等本質上依賴方向，不建議切換。
- Clustering、Density、Betweenness 等切換後會改變可達路徑、分母或三角關係，因此數值不能直接與另一模式混用。
- Coreness 與 Within-module Degree 預設採無向圖。
- 三種社群偵測維持既有演算法，使用排除 0-Degree 後的無向結構；Walktrap 另以互追強度作 edge weight。

詳細影響與設定方式見 [directed 與 undirected 差異](doc/directed與undirected差異.md)。每次執行第 03 階段會把實際設定寫入 `parameter.json`，便於追溯。

## 原始資料注意事項

- `Aisa200_ig.csv` 實際有 203 列；清理人物名稱後形成 200 個唯一節點。
- master list 有 202 個唯一的清理後 IG ID；`oldwangstock` 出現兩列。
- Following CSV 共 203 份。依現行比對邏輯，202 份可對應 master list。
- `dinteroffical-Following-20260128-17-27.csv` 的 source ID 不在 master list；master list 中對應人物的 ID 為 `dinter_1126`，所以現行程式會跳過該檔案。
- 程式不修改原始 CSV。若要修正 ID，應回到資料治理流程確認，不應直接更動此 repo 內的演算法。

## 已產生結果與重跑

repo 已附上依上述順序實際執行所產生的結果。此次執行得到 4,733 條圈內有向 edge；Walktrap、Louvain、Greedy 的 modularity 分別約為 0.1469、0.1759、0.1617。

重跑時同名結果會被覆寫。圖表字型取決於執行環境；若系統字型缺少資料中的韓文字形，Matplotlib 會提出 glyph warning，但不會中止輸出。

輸出檔案與欄位用途見 [data_output 欄位說明](doc/data_output欄位說明.md)。
