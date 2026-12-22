import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error

def plot_accuracy(super_dir, data_type):
    plots_dir = os.path.join(super_dir, "plots", "pythia", data_type)
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    predict_path = os.path.join(super_dir, data_type, "difficulty_prediction_nodup.csv")
    df = pd.read_csv(predict_path).merge(pd.read_csv(os.path.join(super_dir, data_type, "difficulty_labels_nodup.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join(super_dir, "datasets.csv"), index_col = 0), on = "dataset", how = "inner")
    df = df.drop_duplicates(subset = "dataset")

    plt.figure(figsize=(9, 6))
    plt.scatter(df["difficulty"], df["difficulty_prediction"], s = 6)
    mae = mean_absolute_error(df["difficulty"], df["difficulty_prediction"])
    print("Pythia MAE:", round(mae, 3))
    plt.gca().axline((0, 0), slope=1, color='grey', linestyle = "--")
    plt.xlabel("ground truth")
    plt.ylabel("prediction")
    out_path = os.path.join(plots_dir, "pythia_accuracy_nodup.png")
    plt.savefig(out_path)
    plt.clf()



def plot_nodup_effect(super_dir, data_type):
    plots_dir = os.path.join(super_dir, "plots", "pythia", data_type)
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    df = pd.read_csv(os.path.join(super_dir, data_type, "difficulty_labels_nodup.csv")).merge(pd.read_csv(os.path.join(super_dir, data_type, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner", suffixes = ["_nodup", "_old"])
    df = df.merge(pd.read_csv(os.path.join(super_dir, data_type, "selection_stats.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join(super_dir, "datasets.csv"), index_col = 0), on = "dataset", how = "inner")
    df = df[df["dedup_effect"] == df["dedup_effect"]]
    all = len(df)
    df = df[df["dedup_effect"] > 0]
    print("Share of datasets containing identical sequences:", round(len(df) / all, 3))
    df["diff"] = df["difficulty_nodup"] - df["difficulty_old"]
    equal = 0
    increase = 0
    decrease = 0
    for i, row in df.iterrows():
        diff = row["diff"]
        if diff == 0:
            equal += 1
        elif diff > 0:
            increase += 1
        else:
            decrease += 1
    print("Share of these datasets whose difficulty decreases after removing identical sequences:", round(decrease / len(df), 3))
    plt.figure(figsize=(9, 6))
    plt.scatter(df["dedup_effect"], df["diff"], s = 6)
    plt.xlabel("relative taxa difference")
    plt.ylabel("difficulty diff")
    plt.xscale("log")
    plt.gca().axhline(0.0, color='grey', linestyle = "--")
    plt.savefig(os.path.join(plots_dir, "pythia_nodup_effect_rel.png"))
    plt.clf()

super_dir = "data_newnew"
for data_type in ["treebase", "sim"]:
    print(data_type)
    plot_accuracy(super_dir, data_type)
    plot_nodup_effect(super_dir, data_type)
