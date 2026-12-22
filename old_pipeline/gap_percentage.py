import os
import pandas as pd
import matplotlib.pyplot as plt


df = pd.read_csv("data/treebase/gap_percentage.csv")
#df = df.merge(pd.read_csv("data_reworked/treebase/difficulty_labels.csv"), on = "dataset", how = "inner")
print(len(df))
df = df[df["incomparable_taxa"] > 0]
print(len(df))
assert(False)
#df = df[df["size"] < 20]
#df = df[df["seq_len"] < 500]
print(list(df["dataset"]))
print(df)
assert(False)

plt.figure(figsize=(9, 6))
plt.hist(df["gap_percentage"], bins = 20)
plt.savefig("gap_percentage.png")
plt.clf()

plt.figure(figsize=(9, 6))
plt.hist(df["incomparable_taxa"], bins = 20)
plt.yscale("log")
plt.savefig("incomparable_taxa.png")
plt.clf()

df = df[df["incomparable_taxa"] > 10]
datasets = set(df["dataset"])
df_inf = pd.read_csv(os.path.join("data_reworked/sim", "long_branches_inf.csv"))
df_true = pd.read_csv(os.path.join("data_reworked/sim", "long_branches_true.csv"))
long_branches_inf = []
long_branches_true = []
for dataset in datasets:
    long_branches_inf.append(len(df_inf[df_inf["dataset"] == dataset]))
    long_branches_true.append(len(df_true[df_true["dataset"] == dataset]))

plt.figure(figsize=(9, 6))
plt.scatter(df["incomparable_taxa"], long_branches_inf, s = 3, label = "inf")
plt.scatter(df["incomparable_taxa"], long_branches_true, s = 3, label = "true")
plt.xscale("log")
plt.yscale("log")
plt.legend()
plt.savefig("scatter.png")
plt.clf()
