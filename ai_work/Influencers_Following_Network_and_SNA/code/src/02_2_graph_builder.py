"""
程式目的：
    建立 02 與 03 共用的 NetworkX 有向/無向圖物件。

需要的 input 產物：
    - Aisa200_ig.csv
    - data_output/01_make_edge_list_result/username_edge_list.csv

會 output 的產物：
    本檔不直接輸出檔案；會回傳記憶體中的
    G_full_dir、G_full_undir、G_filtered_dir、G_filtered_undir 與 zero_degree_nodes。
"""

from dataclasses import dataclass

import networkx as nx
import pandas as pd


@dataclass
class GraphBundle:
    """集中保存同一張網絡的四種圖版本，避免各模組重複建圖。"""

    G_full_dir: nx.DiGraph # 有向
    G_full_undir: nx.Graph # 無向
    G_filtered_dir: nx.DiGraph
    G_filtered_undir: nx.Graph
    zero_degree_nodes: list


def load_master_data(master_list_path):
    """讀取 Top 200 母體名單，整理節點順序與網紅屬性對照表。"""
    master_df = pd.read_csv(master_list_path)
    master_df.columns = master_df.columns.str.strip()
    master_df["clean_person_name"] = (
        master_df["person_name"].astype(str).str.strip().str.replace(" ", "-")
    )

    # 若清理後名稱重複，只保留第一筆，確保 nodelist 穩定。
    master_df = master_df.drop_duplicates(
        subset=["clean_person_name"], keep="first"
    ).reset_index(drop=True)

    ordered_influencers = master_df["clean_person_name"].tolist()
    attr_maps = {
        "url": dict(zip(master_df["clean_person_name"], master_df["ig_url"])),
        "posts": dict(zip(master_df["clean_person_name"], master_df["posts"])),
        "followers": dict(zip(master_df["clean_person_name"], master_df["Followers"])),
        "following": dict(zip(master_df["clean_person_name"], master_df["Following"])),
        "category": dict(zip(master_df["clean_person_name"], master_df["category"])),
    }

    return master_df, ordered_influencers, attr_maps


def build_dual_networks(edge_list_path, ordered_influencers):
    """由有向 edge list 建立完整網絡與排除 0-Degree 後的網絡。"""
    df_edges = pd.read_csv(edge_list_path)

    # source -> target 代表 source 追蹤 target，因此完整圖先用 DiGraph。
    G_full_dir = nx.from_pandas_edgelist(
        df_edges, source="source", target="target", create_using=nx.DiGraph()
    )
    G_full_dir.add_nodes_from(ordered_influencers)
    G_full_undir = G_full_dir.to_undirected()

    zero_degree_nodes = [n for n in G_full_dir.nodes() if G_full_dir.degree(n) == 0]

    G_filtered_dir = G_full_dir.copy()
    G_filtered_dir.remove_nodes_from(zero_degree_nodes)
    G_filtered_undir = G_filtered_dir.to_undirected()

    return GraphBundle(
        G_full_dir=G_full_dir,
        G_full_undir=G_full_undir,
        G_filtered_dir=G_filtered_dir,
        G_filtered_undir=G_filtered_undir,
        zero_degree_nodes=zero_degree_nodes,
    )


def select_filtered_graph(graphs, mode):
    """依 config 指定回傳排除 0-Degree 後的有向圖或無向圖。"""
    if mode == "undirected":
        return graphs.G_filtered_undir
    return graphs.G_filtered_dir


def select_full_graph(graphs, mode):
    """依 config 指定回傳完整母體的有向圖或無向圖。"""
    if mode == "undirected":
        return graphs.G_full_undir
    return graphs.G_full_dir
