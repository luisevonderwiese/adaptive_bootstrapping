import os
import pandas as pd

base_dir = "data_newnew"
datasets = pd.read_csv(os.path.join(base_dir, "datasets.csv"), index_col = 0)
for data_type in ["treebase", "sim"]:
    print(data_type)
    ml_df = pd.read_csv(os.path.join(base_dir, data_type, "ml_tree_diversity.csv"))
    bs_df = pd.read_csv(os.path.join(base_dir, data_type, "bs_tree_diversity.csv"))
    df = ml_df.merge(bs_df, on = "dataset", how = "inner", suffixes = ["_ml", "_bs"])
    df = df.merge(datasets, on = "dataset", how = "inner")
    counting_df = df[df["avg_rf_dist_bs"] >= df["avg_rf_dist_ml"]]
    print("Share of datasets with avg. RF distance among replicate trees >= among ML trees:", round(len(counting_df) / len(df), 4))
    counting_df = df[df["number_unique_bs"] >= df["number_unique_ml"]]
    print("Share of datasets with at least as many unique topologies among replicate trees as among ML trees:", round(len(counting_df) / len(df), 4))
