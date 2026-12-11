"""
Compare SNA metric differences between two network_metrics_report.csv files.

Default run:
    set4_directd - set3_undirectd
"""

from pathlib import Path
import argparse

import pandas as pd


CODE_ROOT = Path(__file__).resolve().parent

# ============================================================
# Parameters
# ============================================================
INPUT_DIR1 = CODE_ROOT / "test" / "set4_directd"
INPUT_DIR2 = CODE_ROOT / "test" / "set3_undirectd"
OUTPUT_DIR = CODE_ROOT / "test" / "set4_set3_compare"
OUTPUT_NAME = "following_direct_undirect_compare.csv"
SNA_COMPARE = ["Betweenness", "Eigenvector", "Local Clustering", "Degree"]

# Options:
#   "inputdir1_minus_inputdir2" = inputdir1 metric - inputdir2 metric
#   "inputdir2_minus_inputdir1" = inputdir2 metric - inputdir1 metric
MODE = "inputdir1_minus_inputdir2"


METRICS_FILENAME = "network_metrics_report.csv"
PERSON_COLUMN = "Person_Name"

SNA_COLUMN_ALIASES = {
    "Betweenness": "Betweenness_Centrality",
    "Eigenvector": "Eigenvector_Centrality",
    "Local Clustering": "Local_Clustering_Coefficient",
    "Degree": "Degree (度數)",
}

MODE_CHOICES = {
    "inputdir1_minus_inputdir2",
    "inputdir2_minus_inputdir1",
}


def parse_args():
    parser = argparse.ArgumentParser(
        description="Compare SNA metric differences between two output directories."
    )
    parser.add_argument("--inputdir1", default=str(INPUT_DIR1))
    parser.add_argument("--inputdir2", default=str(INPUT_DIR2))
    parser.add_argument("--outputdir", default=str(OUTPUT_DIR))
    parser.add_argument("--outputname", default=OUTPUT_NAME)
    parser.add_argument("--mode", default=MODE, choices=sorted(MODE_CHOICES))
    parser.add_argument(
        "--sna-compare",
        nargs="+",
        default=SNA_COMPARE,
        help='Metrics to compare, e.g. "Betweenness" "Eigenvector" "Degree".',
    )
    return parser.parse_args()


def folder_label(input_dir):
    return Path(input_dir).resolve().name


def resolve_metric_column(df, sna_name):
    if sna_name in SNA_COLUMN_ALIASES:
        column_name = SNA_COLUMN_ALIASES[sna_name]
        if column_name in df.columns:
            return column_name

    if sna_name in df.columns:
        return sna_name

    normalized_target = _normalize_column_name(sna_name)
    for column_name in df.columns:
        if _normalize_column_name(column_name) == normalized_target:
            return column_name

    raise KeyError(
        f"Cannot find column for SNA metric '{sna_name}'. "
        f"Available columns: {list(df.columns)}"
    )


def _normalize_column_name(column_name):
    return "".join(ch.lower() for ch in str(column_name) if ch.isalnum())


def load_metrics(input_dir):
    metrics_path = Path(input_dir) / METRICS_FILENAME
    if not metrics_path.exists():
        raise FileNotFoundError(f"Cannot find required file: {metrics_path}")

    df = pd.read_csv(metrics_path)
    if PERSON_COLUMN not in df.columns:
        raise KeyError(f"Missing required column '{PERSON_COLUMN}' in {metrics_path}")

    return df


def build_compare_dataframe(df1, df2, inputdir1, inputdir2, sna_compare, mode):
    label1 = folder_label(inputdir1)
    label2 = folder_label(inputdir2)
    rows = []

    lookup1 = df1.set_index(PERSON_COLUMN)
    lookup2 = df2.set_index(PERSON_COLUMN)
    common_influencers = lookup1.index.intersection(lookup2.index)

    if common_influencers.empty:
        raise ValueError("No shared influencers found between the two input files.")

    for order, sna_name in enumerate(sna_compare):
        col1 = resolve_metric_column(df1, sna_name)
        col2 = resolve_metric_column(df2, sna_name)

        metric_rows = pd.DataFrame(
            {
                "sna": sna_name,
                "influencer": common_influencers,
                label1: pd.to_numeric(lookup1.loc[common_influencers, col1], errors="coerce").fillna(0),
                label2: pd.to_numeric(lookup2.loc[common_influencers, col2], errors="coerce").fillna(0),
                "_sna_order": order,
            }
        )

        if mode == "inputdir1_minus_inputdir2":
            metric_rows["different"] = metric_rows[label1] - metric_rows[label2]
        elif mode == "inputdir2_minus_inputdir1":
            metric_rows["different"] = metric_rows[label2] - metric_rows[label1]
        else:
            raise ValueError(f"Unsupported mode: {mode}")

        rows.append(metric_rows)

    compare_df = pd.concat(rows, ignore_index=True)
    compare_df = compare_df.sort_values(
        by=["_sna_order", "different"],
        ascending=[True, False],
        kind="mergesort",
    )

    return compare_df[["sna", "influencer", label1, label2, "different"]]


def export_compare_csv(compare_df, outputdir, outputname):
    output_path = Path(outputdir) / outputname
    output_path.parent.mkdir(parents=True, exist_ok=True)
    compare_df.to_csv(output_path, index=False, encoding="utf-8-sig")
    return output_path


def main():
    args = parse_args()

    df1 = load_metrics(args.inputdir1)
    df2 = load_metrics(args.inputdir2)
    compare_df = build_compare_dataframe(
        df1=df1,
        df2=df2,
        inputdir1=args.inputdir1,
        inputdir2=args.inputdir2,
        sna_compare=args.sna_compare,
        mode=args.mode,
    )
    output_path = export_compare_csv(compare_df, args.outputdir, args.outputname)

    print(f"Saved compare CSV: {output_path}")
    print(f"Rows: {len(compare_df)}")
    print(f"Mode: {args.mode}")


if __name__ == "__main__":
    main()
    print('all done')
