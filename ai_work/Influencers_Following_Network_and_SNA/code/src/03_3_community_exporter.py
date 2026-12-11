"""
程式目的：
    輸出 03 的社群偵測結果與中觀指標。

需要的 input 產物：
    - Walktrap、Louvain、Greedy 的 all_results dictionary

會 output 的產物：
    - data_output/03_community_compute_result/community_master.json
"""

import json


def load_json(path):
    """用 UTF-8 讀取 JSON，維持舊版讀檔方式。"""
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def export_community_results(config, all_results):
    """將三種演算法結果寫入 community_master.json。"""
    config.COMMUNITY_MASTER_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(config.COMMUNITY_MASTER_PATH, "w", encoding="utf-8") as f:
        json.dump(all_results, f, ensure_ascii=False, indent=2)

    print(f"\n--- 分群與中觀指標結果已成功儲存至 {config.COMMUNITY_MASTER_PATH} ---")
