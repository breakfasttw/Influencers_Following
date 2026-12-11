# 01_make_edge_list.py 說明

## 目的

把 master list 與 203 份 Following CSV 對照，建立研究母體內的有向追蹤關係。edge 的方向為 `source -> target`，表示 source 追蹤 target。

## 輸入

- `data_input/Aisa200_ig.csv`
- `data_input/following_list/top200/*.csv`

master list 必須包含 `person_name`、`ig_id`。每份 Following CSV 必須包含 `username`、`ig_user_id`。

## 處理規則

1. `ig_id` 去除前後空白並轉為小寫。
2. `person_name` 依原程式規則清理空白與標點，作為 graph node 名稱。
3. 由檔名中 `-Following` 之前的文字取得 source ID。
4. 只保留 target username 也存在於 master list 的圈內關係。
5. 排除自己追蹤自己。
6. 對 `source, target` 去除重複 edge。
7. 另以 `ig_user_id` 統計各 source 的 distinct following 與原始列數。

## 輸出

輸出至 `data_output/01_make_edge_list_result/`：

- `username_edge_list.csv`：欄位為 `source`, `target`。
- `username_total_following.csv`：欄位為 `source`, `distinct_following`, `origin_following`。

## 已知資料狀況

`dinteroffical-Following-20260128-17-27.csv` 無法以現行 source ID 規則對應 master list，因此會被跳過。程式仍會讀取資料夾中的全部檔名，但不會為未配對 source 產生 edge。

