import os
import pandas as pd

def load_data(data_type, branch_stats):
    print("loading data", data_type, branch_stats)
    data_dir = os.path.join("data", data_type)
    input_df = pd.read_csv(os.path.join(data_dir, branch_stats + "_branch_stats.csv"), index_col=0)
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join("data/treebase/gap_percentage.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "difficulty_prediction.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "selection_stats.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df[input_df["incomparable_taxa"] == 0]
    print(str(len(input_df)), "branches")
    print(str(len(list(set(input_df["dataset"])))), "datasets")
    return set(input_df["dataset"])

for branch_stats in ["best", "best_default"]:
    datasets = set()
    for data_type in ["sim", "treebase"]:
        if len(datasets) == 0:
            datasets = load_data(data_type, branch_stats)
        else:
            datasets = datasets.intersection(load_data(data_type, branch_stats))
    df = pd.DataFrame(data = list(datasets), columns = ["dataset"])
    df.to_csv(os.path.join("data", branch_stats + "_datasets.csv"))
