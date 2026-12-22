import os
import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv(os.path.join("data/treebase/difficulty_labels.csv")).merge(pd.read_csv(os.path.join("data/sim/difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner", suffixes = ["_emp", "_sim"])
df = df.merge(pd.read_csv("data/treebase/gap_percentage.csv"), on = "dataset", how = "inner")
#df2 = pd.read_csv("data/treebase/gap_percentage.csv")
#print(max(df2["incomparable_taxa"]))
#df = df[df["incomparable_taxa"] > 10]

plt.figure(figsize=(9, 6))
plt.scatter(df["difficulty_emp"], df["difficulty_sim"], s = 6)
plt.gca().axline((0, 0), slope=1, color='grey', linestyle = "--")
plt.xlabel("empirical")
plt.ylabel("simulated")
out_path = "diffculty_emp_sim.png"
plt.savefig(out_path)
plt.clf()
