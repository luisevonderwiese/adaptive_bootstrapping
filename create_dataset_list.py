import os
import pandas as pd

def load_data(super_dir, data_type):
    print("loading data", data_type)
    data_dir = os.path.join(super_dir, data_type)
    input_df = pd.read_csv(os.path.join(data_dir, "standard.csv"), index_col=0).filter(['dataset'], axis=1).drop_duplicates()
    collapsed_df = pd.read_csv(os.path.join(data_dir, "collapsed.csv"), index_col=0).filter(['dataset'], axis=1).drop_duplicates()
    input_df = input_df.merge(collapsed_df, on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "difficulty_labels_nodup.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "selection_stats.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df[input_df["dataset"] != "15191_23"]
    assert len(input_df[input_df["undef_seq"] > 0]) == 0 #this should not have an effect. check!
    return set(input_df["dataset"])

super_dir = "data_newnew"
datasets = set()
for data_type in ["sim", "treebase"]:
    if len(datasets) == 0:
        datasets = load_data(super_dir, data_type)
    else:
        datasets = datasets.intersection(load_data(super_dir, data_type))
df = pd.DataFrame(data = list(datasets), columns = ["dataset"])
print("Number of datasets (paired empirical and simulated MSAs):", len(df))
df.to_csv(os.path.join(super_dir, "datasets.csv"))
