"""
程式目的：
    繪製 04_visual_generator.py 的加權社群網絡圖。

需要的 input 產物：
    - 繪圖用有向圖 G_draw
    - 佈局用無向圖 G_layout
    - community membership 與 leader_map
    - network_metrics_report.csv 轉成的 metrics_lookup

會 output 的產物：
    - data_output/04_visual_generator_result/{Algorithm}/social_network_graph_weighted{suffix}.png
"""

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import networkx as nx
from adjustText import adjust_text


def draw_network_map(
    config,
    G_draw,
    G_layout,
    communities,
    metrics_lookup,
    leader_map,
    alg_name,
    q_score,
    zero_count,
    output_dir,
    suffix,
):
    """依舊版視覺化規則繪製社群網絡圖。"""
    plt.figure(figsize=(24, 24))
    plt.rcParams["font.sans-serif"] = config.FONT_SETTING
    plt.rcParams["axes.unicode_minus"] = False

    # spring_layout 使用固定 seed，讓節點佈局盡量可重現。
    pos = nx.spring_layout(
        G_layout,
        k=config.SPRING_LAYOUT_K,
        iterations=config.SPRING_LAYOUT_ITERATIONS,
        seed=config.SPRING_LAYOUT_SEED,
        weight=config.SPRING_LAYOUT_WEIGHT,
    )

    legend_handles = []
    for i, leader in leader_map.items():
        group_label = chr(i + 65)
        member_count = len(communities[i])
        label = f"{group_label} ({member_count}): {leader}"
        if i == 12:
            label += " (其他小群)"
        legend_handles.append(
            mpatches.Patch(
                color=config.CUSTOM_COLORS[i % len(config.CUSTOM_COLORS)], label=label
            )
        )

    in_col = "In_Degree (被追蹤數)"
    # 節點大小公式：In_Degree * multiplier + base。
    node_sizes = [
        metrics_lookup.get(n, {}).get(in_col, 0) * config.NODE_SIZE_IN_DEGREE_MULTIPLIER
        + config.NODE_SIZE_BASE
        for n in G_draw.nodes()
    ]

    node_to_group = {n: i for i, comm in enumerate(communities) for n in comm}
    node_colors = [
        config.CUSTOM_COLORS[node_to_group.get(n, 12) % len(config.CUSTOM_COLORS)]
        for n in G_draw.nodes()
    ]

    weights = [d["weight"] for _, _, d in G_draw.edges(data=True)]
    max_w = max(weights) if weights else 1
    # 邊寬公式：依邊權重正規化後放大，互追邊會比單向邊更粗。
    edge_widths = [(w / max_w) * 3 + 0.2 for w in weights]

    nx.draw_networkx_edges(
        G_draw,
        pos,
        width=edge_widths,
        alpha=0.45,
        edge_color="#3E3D3D",
        arrows=True,
        arrowsize=8,
        arrowstyle="-|>",
    )

    nx.draw_networkx_nodes(
        G_draw,
        pos,
        node_size=node_sizes,
        node_color=node_colors,
        alpha=0.75,
        edgecolors="white",
    )

    texts = [
        plt.text(pos[n][0], pos[n][1], n, fontsize=8, fontweight="bold")
        for n in G_draw.nodes()
        if metrics_lookup.get(n, {}).get(in_col, 0) > config.LABEL_IN_DEGREE_THRESHOLD
    ]

    if texts:
        adjust_text(
            texts,
            arrowprops=dict(arrowstyle="-", linestyle="--", color="#395182", lw=0.4),
        )

    plt.title(f"台灣網紅社群追蹤互動網絡分析 - {alg_name}", fontsize=36, pad=120)
    plt.suptitle(
        f"演算法: {alg_name} | Q 度: {q_score:.4f} | 已排除 {zero_count} 位孤島網紅",
        fontsize=21,
        y=0.93,
    )

    plt.legend(
        handles=legend_handles,
        title="社群分群核心領袖",
        loc="upper left",
        bbox_to_anchor=(1.01, 1),
        prop={"size": 14},
        title_fontsize=16,
        frameon=True,
        shadow=True,
        borderpad=1,
    )

    ax = plt.gca()
    for spine in ["top", "bottom", "left", "right"]:
        ax.spines[spine].set_visible(False)

    save_path = output_dir / f"social_network_graph_weighted{suffix}.png"
    plt.savefig(save_path, bbox_inches="tight", dpi=config.PNG_DPI)
    plt.close()
    print(f"   - 圖檔已儲存: {save_path}")
