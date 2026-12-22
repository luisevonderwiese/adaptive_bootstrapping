import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats

data_dir = "data/sim"
plots_dir = os.path.join(data_dir, "plots")
if not os.path.isdir(plots_dir):
    os.makedirs(plots_dir)
input_df = pd.read_csv(os.path.join(data_dir, "best_branch_stats.csv"), index_col=0)
input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner")
input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "selection_stats.csv"), index_col=0), on = "dataset", how = "inner")
input_df["sites_over_taxa"] = input_df["seq_len"] / input_df["size"]


input_df = input_df[input_df["difficulty"] < 0.5]
input_df = input_df[input_df["collapsed"] == False]
affected_branches = []
seq_lens = []
sots = []
datasets = list(set(input_df["dataset"]))
for dataset in datasets:
    print(dataset)
    sub_df = input_df[input_df["dataset"] == dataset]
    branches = len(sub_df)
    sub_df = sub_df[sub_df["inTrue"] == False]
    affected_branches.append(len(sub_df) / branches)
    sots.append(sub_df.iloc[0]["sites_over_taxa"])
    seq_lens.append(sub_df.iloc[0]["seq_len"])

plt.figure(figsize=(9, 6))
plt.scatter(seq_lens, affected_branches, s = 3)
plt.xscale("log")
plt.xlabel("sequence length")
plt.ylabel("ratio of incorrect branches")
plt.savefig(os.path.join(plots_dir, "incorrect_branches_seq_len.png"))
plt.clf()

plt.figure(figsize=(9, 6))
plt.scatter(sots, affected_branches, s = 3)
plt.xscale("log")
plt.xlabel("sequence length")
plt.ylabel("ratio of incorrect branches")
plt.savefig(os.path.join(plots_dir, "incorrect_branches_sot.png"))
plt.clf()
