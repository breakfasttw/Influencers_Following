"""
程式目的：
    輸出 04_visual_generator.py 的社群分群 CSV 報表。

需要的 input 產物：
    - community_master.json 中的 community membership
    - network_metrics_report.csv 轉成的 metrics_lookup
    - 04 推得的 zero-degree node list

會 output 的產物：
    - data_output/04_visual_generator_result/{Algorithm}/community_grouping_report_final{suffix}.csv
"""

import pandas as pd


def export_grouping_csv(communities, metrics_lookup, zero_nodes, output_dir, suffix):
    """輸出社群成員報表，並回傳每群核心領袖供網絡圖 legend 使用。"""
    report_data = []
    in_col = "In_Degree (被追蹤數)"
    leader_map = {}

    for i, comm in enumerate(communities):
        group_label = chr(i + 65)
        # 核心領袖定義：該社群內 In_Degree 最高者。
        leader = max(comm, key=lambda n: metrics_lookup.get(n, {}).get(in_col, 0))
        leader_map[i] = leader

        display_name = f"{group_label} (其他小群)" if i == 12 else group_label
        report_data.append(
            {
                "派系名稱": display_name,
                "成員總數": len(comm),
                "核心領袖": leader,
                "所有成員": " | ".join(map(str, comm)),
            }
        )

    # Keep the original behavior: zero-degree nodes are listed in CSV only.
    if zero_nodes:
        report_data.append(
            {
                "派系名稱": "0-Degree (孤島)",
                "成員總數": len(zero_nodes),
                "核心領袖": "N/A",
                "所有成員": " | ".join(map(str, zero_nodes)),
            }
        )

    df_report = pd.DataFrame(report_data)
    save_path = output_dir / f"community_grouping_report_final{suffix}.csv"
    df_report.to_csv(save_path, index=False, encoding="utf-8-sig")
    return leader_map
