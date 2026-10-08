import os
import pandas as pd
import matplotlib.pyplot as plt

data_dir = "data/treebase" # "data/sim"
plots_dir = os.path.join(data_dir, "plots")
if not os.path.isdir(plots_dir):
    os.makedirs(plots_dir)
branch_df = pd.read_csv(os.path.join(data_dir, "branch_stats.csv"), index_col=0)
dataset_df = pd.read_csv(os.path.join(data_dir, "difficulty_labels.csv"))

datasets = list(set(dataset_df["dataset"]))
dataset_df["zero_ratio"] = float("nan")
for dataset in datasets:
    print(dataset)
    all = len(branch_df[branch_df["dataset"] == dataset])
    if all == 0:
        continue
    zero = len(branch_df[(branch_df["dataset"] == dataset) & (branch_df["zero"] == True)])
    dataset_df.loc[dataset_df["dataset"] == dataset, "zero_ratio"] = zero / all

plt.figure(figsize=(9, 6))
plt.scatter(dataset_df["zero_ratio"], dataset_df["difficulty"], s = 3)
plt.xlabel("zero_ratio")
plt.ylabel("difficulty")
plt.savefig(os.path.join(plots_dir, "difficulty_scatte.png"))
