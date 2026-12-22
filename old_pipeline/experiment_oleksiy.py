import os
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score, brier_score_loss
from tabulate import tabulate


def add_fancy_legend():
    ax = plt.gca()
    box = ax.get_position()
    ax.set_position([box.x0, box.y0 + box.height * 0.05, box.width, box.height * 0.95])
    ax.legend(loc='lower center', bbox_to_anchor=(0.5, 0), ncol=5)

def get_interval_label(r):
    return "[" + str(r[0]) + ", " + str(r[1]) + ")"

def load_data(path):
    input_df = pd.read_csv(path, index_col=0)
    return input_df

def get_window_df(df, support_data):
    df = df[df[support_data] == df[support_data]]
    window_size = 10
    res = []
    support_value = window_size / 2
    while support_value <= 100 - window_size / 2:
        min_val = support_value - window_size / 2
        max_val = support_value + window_size / 2
        window = df[df[support_data] > min_val]
        window = window[window[support_data] < max_val]
        if len(window) == 0:
            in_true = 0
        else:
            in_true = len(window[window["inTrue"] == True]) / len(window)
        res.append([support_value, in_true])
        support_value += window_size
    window_df = pd.DataFrame(res, columns = ["support_value", "fraction_in_tt"])
    return window_df

plots_dir = os.path.join("oleksiy_plots")
if not os.path.isdir(plots_dir):
    os.makedirs(plots_dir)

dfs = {}
dfs["collapsed"] = load_data("data/sim/best_branch_stats.csv")

df = load_data("data/sim/best_default_branch_stats.csv")
dfs["not collapsed"] = df
#df = df.merge(load_data("data/sim/best_branch_stats.csv"), on = ["dataset", "branchID"], how = "inner", suffixes = ["", "_other"])
#df = df[df["collapsed_other"] == False]
#dfs["ref_collapsed"] = df

for name, df in dfs.items():
    if name in ["nothing_collapsed", "ref_collapsed", "not collapsed"]:
        support_data = "sbs_Support_default"
    else:
        support_data = "sbs_Support"
    window_df = get_window_df(df, support_data)

    x_values = window_df["support_value"]
    y_values = window_df["fraction_in_tt"]
    y_values = [y for _, y in sorted(zip(x_values, y_values))]
    x_values = x_values.sort_values()
    plt.scatter(x_values, y_values, s = 10)
    plt.plot(x_values, y_values, label = support_data)
    plt.plot([0, 100], [0, 1], color='grey', linestyle='--')
    plt.xlabel("support value")
    plt.ylabel("fraction in true tree")
    add_fancy_legend()
    plt.savefig(os.path.join(plots_dir, "plot_" + name + ".png"))
    plt.clf()

alphas = {}
powers = {}
scores = []
for name, df in dfs.items():
    if name in ["nothing_collapsed", "ref_collapsed", "not collapsed"]:
        support_data = "sbs_Support_default"
    else:
        support_data = "sbs_Support"
        df = df[df[support_data] == df[support_data]]
    thresholds = list(set(df[support_data]))
    alphas[name] = []
    powers[name] = []
    for threshold in thresholds:
        below = df[df[support_data] <= threshold]
        above = df[df[support_data] > threshold]
        tn = len(below[below["inTrue"] == False])
        fn = len(below[below["inTrue"] == True])
        fp = len(above[above["inTrue"] == False])
        tp = len(above[above["inTrue"] == True])
        if fp + tn == 0 or fn + tp == 0:
            continue
        alphas[name].append(fp / (fp + tn))
        powers[name].append(tp / (fn + tp))

    plt.plot(alphas[name], powers[name], label = name)

    predicts = []
    for i, row in df.iterrows():
        assert row[support_data] == row[support_data]
        predicts.append(row[support_data] /  100.0)

    auc = roc_auc_score(list(df["inTrue"]), predicts)
    brier = brier_score_loss(list(df["inTrue"]), predicts)
    scores.append([name, auc, brier])

plt.legend()
plt.savefig(os.path.join(plots_dir, "auc.png"))
plt.clf()

print(tabulate(scores, headers = ["name", "auc", "brier"], tablefmt = "pipe"))
