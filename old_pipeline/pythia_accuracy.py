import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.metrics import mean_absolute_error, mean_absolute_percentage_error

def plot_accuracy(base_dir, data_type, nodup_prediction):
    plots_dir = os.path.join(base_dir, data_type, "plots")
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    if nodup_prediction:
        predict_path = os.path.join(base_dir, data_type, "difficulty_prediction_nodup.csv")
    else:
        predict_path = os.path.join(base_dir, data_type, "difficulty_prediction.csv")
    df = pd.read_csv(predict_path).merge(pd.read_csv(os.path.join(base_dir, data_type, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join("data/treebase/gap_percentage.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join("data", branch_stats + "_datasets.csv"), index_col = 0), on = "dataset", how = "inner")
    df = df[df["incomparable_taxa"] == 0]
    plt.figure(figsize=(9, 6))
    plt.scatter(df["difficulty"], df["difficulty_prediction"], s = 6)
    mae = mean_absolute_error(df["difficulty"], df["difficulty_prediction"])
    mape = mean_absolute_percentage_error(df["difficulty"], df["difficulty_prediction"])
    print(data_type)
    print("MAE", str(mae))
    print("MAPE", str(mape))
    plt.gca().axline((0, 0), slope=1, color='grey', linestyle = "--")
    plt.xlabel("ground truth")
    plt.ylabel("prediction")
    if nodup_prediction:
        out_path = os.path.join(plots_dir, "pythia_accuracy_nodup.png")
    else:
        out_path = os.path.join(plots_dir, "pythia_accuracy.png")
    plt.savefig(out_path)
    plt.clf()


def plot_collapse_effect(base_dir, data_type):
    print(data_type)
    plots_dir = os.path.join(base_dir, data_type, "plots")
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    df = pd.read_csv(os.path.join(base_dir, data_type, "difficulty_labels_collapsed.csv")).merge(pd.read_csv(os.path.join(base_dir, data_type, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join("data", branch_stats + "_datasets.csv"), index_col = 0), on = "dataset", how = "inner")
    plt.figure(figsize=(9, 6))
    plt.scatter(df["difficulty"], df["difficulty_collapsed"], s = 6)
    #mae = mean_absolute_error(df["difficulty"], df["difficulty_collapsed"])
    #mape = mean_absolute_percentage_error(df["difficulty"], df["difficulty_collapsed"])
    #print(mae)
    #print(mape)
    plt.xlabel("ground truth")
    plt.ylabel("groud truth (collapsed)")
    plt.savefig(os.path.join(plots_dir, "pythia_collapsed.png"))
    plt.clf()


def plot_collapse_effect(base_dir, data_type):
    plots_dir = os.path.join(base_dir, data_type, "plots")
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    df = pd.read_csv(os.path.join(base_dir, data_type, "difficulty_labels_collapsed.csv")).merge(pd.read_csv(os.path.join(base_dir, data_type, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner")
    plt.figure(figsize=(9, 6))
    plt.scatter(df["difficulty"], df["difficulty_collapsed"], s = 6)
    plt.xlabel("ground truth")
    plt.ylabel("groud truth (collapsed)")
    plt.savefig(os.path.join(plots_dir, "pythia_collapsed.png"))
    plt.clf()

def plot_nodup_effect(base_dir, base_dir_nodup, data_type):
    plots_dir = os.path.join(base_dir_nodup, data_type, "plots")
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    df = pd.read_csv(os.path.join(base_dir_nodup, data_type, "difficulty_labels.csv")).merge(pd.read_csv(os.path.join(base_dir, data_type, "difficulty_labels.csv"), index_col=0), on = "dataset", how = "inner", suffixes = ["_nodup", "_old"])
    df = df.merge(pd.read_csv(os.path.join(base_dir_nodup, data_type, "dedup_effect.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join("data/treebase/gap_percentage.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join("data", branch_stats + "_datasets.csv"), index_col = 0), on = "dataset", how = "inner")
    df = df[df["incomparable_taxa"] == 0]
    df = df[df["effect"] == df["effect"]]
    all = len(df)
    df = df[df["effect"] > 0]
    print("Ratio with removed duplicates", (len(df) /  all))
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

    #print("equal", str(equal / len(df)))
    #print("increase", str(increase / len(df)))
    print("decrease", str(decrease / len(df)))

    #plt.figure(figsize=(9, 6))
    #plt.scatter(df["difficulty_old"], df["difficulty_nodup"], s = 6)
    #plt.xlabel("difficult (original)")
    #plt.ylabel("difficulty (no dup.)")
    #plt.gca().axline((0, 0), slope=1, color='grey', linestyle = "--")
    #plt.savefig(os.path.join(plots_dir, "pythia_nodup_effect.png"))
    #plt.clf()

    plt.figure(figsize=(9, 6))
    plt.scatter(df["relative_effect"], df["diff"], s = 6)
    plt.xlabel("relative taxa difference")
    plt.ylabel("difficulty diff")
    plt.xscale("log")
    plt.gca().axhline(0.0, color='grey', linestyle = "--")
    plt.savefig(os.path.join(plots_dir, "pythia_nodup_effect_rel.png"))
    plt.clf()
    #print(np.mean(df[df["diff"] > 0]["relative_effect"]))
    #print(np.mean(df[df["diff"] <= 0]["relative_effect"]))

def plot_emp_sim(base_dir):
    plots_dir = os.path.join(base_dir, "plots")
    if not os.path.isdir(plots_dir):
        os.makedirs(plots_dir)
    sim_path = os.path.join(base_dir, "sim", "difficulty_labels.csv")
    emp_path = os.path.join(base_dir, "treebase", "difficulty_labels.csv")
    df = pd.read_csv(emp_path).merge(pd.read_csv(sim_path, index_col=0), on = "dataset", how = "inner", suffixes = ["_emp", "_sim"])
    df = df.merge(pd.read_csv(os.path.join("data/treebase/gap_percentage.csv"), index_col=0), on = "dataset", how = "inner")
    df = df.merge(pd.read_csv(os.path.join("data", branch_stats + "_datasets.csv"), index_col = 0), on = "dataset", how = "inner")
    df = df[df["incomparable_taxa"] == 0]
    sub_df = df[df["difficulty_emp"] > 0.8]
    print(len(sub_df))
    sub_df = df[df["difficulty_sim"] > 0.8]
    print(len(sub_df))
    plt.figure(figsize=(9, 6))
    plt.scatter(df["difficulty_emp"], df["difficulty_sim"], s = 6)
    plt.gca().axline((0, 0), slope=1, color='grey', linestyle = "--")
    plt.gca().set_xlim(-0.05, 1.05)
    plt.gca().set_ylim(-0.05, 1.05)
    plt.xlabel("empirical")
    plt.ylabel("simulated")
    out_path = os.path.join(plots_dir, "diffculty_emp_sim.png")
    plt.savefig(out_path)
    plt.clf()


branch_stats = "best_default" # only to ensure correct set of datasets is used
plot_accuracy("data", "sim", True)
plot_accuracy("data", "treebase", True)

plot_nodup_effect("data_reworked", "data", "sim")
plot_nodup_effect("data_reworked", "data", "treebase")

plot_emp_sim("data")
