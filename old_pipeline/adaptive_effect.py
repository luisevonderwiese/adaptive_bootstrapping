import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

for cat in ["treebase", "sim"]:
    df = pd.read_csv(os.path.join("data", cat, "best_branch_stats.csv")).merge(pd.read_csv(os.path.join("data", cat, "best_branch_stats_noadp.csv")), on = ["dataset", "branchID"], how = "inner")
    df["support_diff"] = df["sbs_Support"] - df["sbs_Support_noadp"]
    df = df[df["support_diff"] == df["support_diff"]]
    print("Mean diff", str(np.mean(df["support_diff"])))
    print("Std. diff", str(np.std(df["support_diff"])))
    print("Percentage difference below 5:", str(100 * (len(df[df["support_diff"] < 5]) / len(df))))
