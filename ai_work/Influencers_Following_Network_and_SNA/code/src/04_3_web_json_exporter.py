"""
程式目的：
    輸出 04_visual_generator.py 的 web-ready nodes/links JSON。

需要的 input 產物：
    - 繪圖用有向圖 G_draw
    - community membership
    - network_metrics_report.csv 轉成的 micro metrics lookup
    - community_master.json 中的 meso metrics

會 output 的產物：
    - data_output/04_visual_generator_result/{Algorithm}/nodes_edges{suffix}.json
"""

import json

import pandas as pd


def export_web_json(config, G_draw, communities, metrics_lookup, alg_result, output_dir, suffix):
    """建立既有前端視覺化使用的 nodes/links 巢狀 JSON。"""
    nodes_json = []
    node_to_group = {n: i for i, comm in enumerate(communities) for n in comm}
    node_cluster_metrics = alg_result.get("node_metrics", {})

    for node in G_draw.nodes():
        group_idx = node_to_group.get(node, 12)
        micro = metrics_lookup.get(node, {})
        meso = node_cluster_metrics.get(node, {})

        nodes_json.append(
            {
                "id": node,
                "name": node,
                "group": chr(group_idx + 65),
                "color": config.CUSTOM_COLORS[group_idx % len(config.CUSTOM_COLORS)],
                # val 控制前端節點大小，沿用舊版公式：1 + In_Degree / 4。
                "val": 1 + micro.get("In_Degree (被追蹤數)", 0) / 4,
                "metrics": {
                    "in_degree": int(micro.get("In_Degree (被追蹤數)", 0)),
                    "out_degree": int(
                        micro.get("Out_Degree (主動追蹤數)", 0)
                    )
                    if pd.notna(micro.get("Out_Degree (主動追蹤數)"))
                    else 0,
                    "degree": int(micro.get("Degree (度數)", 0))
                    if pd.notna(micro.get("Degree (度數)"))
                    else 0,
                    "mutual": int(micro.get("Mutual_Follow (互追數)", 0)),
                    "between_centrality": float(
                        micro.get("Betweenness_Centrality", 0.0)
                    ),
                    "Eigenvector Centrality": float(
                        micro.get("Eigenvector_Centrality", 0.0)
                    ),
                    "Local Clustering Coefficient": float(
                        micro.get("Local_Clustering_Coefficient", 0.0)
                    ),
                    "Core-periphery Coreness": int(
                        micro.get("Core-periphery_Coreness", 0)
                    ),
                },
                "metrics_cluster": {
                    "Within-module Degree": float(
                        meso.get("Within_module_Degree", 0.0)
                    ),
                    "Participation Coefficient": float(
                        meso.get("Participation_Coefficient", 0.0)
                    ),
                },
                "Following": int(micro.get("Following", 0))
                if pd.notna(micro.get("Following"))
                else 0,
                "Followers": int(micro.get("Followers", 0))
                if pd.notna(micro.get("Followers"))
                else 0,
                "posts": int(micro.get("posts", 0))
                if pd.notna(micro.get("posts"))
                else 0,
                "category": str(micro.get("category", "unknown")),
            }
        )

    # links 保留 source、target、type、value，維持舊版前端格式。
    links_json = [
        {"source": u, "target": v, "type": d["type"], "value": d["weight"]}
        for u, v, d in G_draw.edges(data=True)
    ]

    json_path = output_dir / f"nodes_edges{suffix}.json"
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump({"nodes": nodes_json, "links": links_json}, f, ensure_ascii=False, indent=2)
