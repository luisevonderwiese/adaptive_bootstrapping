import os
import numpy as np
import pandas as pd

import matplotlib.pyplot as plt
from sklearn.metrics import roc_auc_score
from scipy.stats import pearsonr

# All analyses use FBP support values and group the MSAs by their (ground truth) difficulty.
SUPPORT = "sbs_Support"
GROUP_BY = "difficulty"
LEVEL_OF_RISK = 0.1

# Convention: a branch is accepted (H0 "branch is incorrect" rejected) if its BS value is >= threshold.


def difficulty_zero_corr(df):
    """Pearson correlation between the difficulty and the proportion of zero-branches per dataset."""
    datasets = list(set(df["dataset"]))
    difficulties = []
    zero_ratios = []
    for dataset in datasets:
        sub_df = df[df["dataset"] == dataset]
        difficulties.append(sub_df.iloc[0][GROUP_BY])
        sub_df_zero = sub_df[sub_df["zero"] == True]
        zero_ratios.append(len(sub_df_zero) / len(sub_df))
    res = pearsonr(difficulties, zero_ratios)
    return res.statistic, res.pvalue


def get_stats(df, threshold):
    """Confusion-matrix based statistics when accepting all branches with BS >= threshold."""
    stats = {}
    stats["threshold"] = threshold
    rejected = df[df[SUPPORT] < threshold]
    accepted = df[df[SUPPORT] >= threshold]
    tn = len(rejected[rejected["inTrue"] == False])
    fn = len(rejected[rejected["inTrue"] == True])
    fp = len(accepted[accepted["inTrue"] == False])
    tp = len(accepted[accepted["inTrue"] == True])
    stats["confidence"] = tn / (fp + tn) if fp + tn > 0 else float("nan")
    stats["power"] = tp / (fn + tp) if fn + tp > 0 else float("nan")
    stats["precision"] = tp / (tp + fp) if tp + fp > 0 else float("nan")
    return stats


def threshold(df):
    """Lowest BS value t such that accepting BS >= t yields a confidence >= 1 - LEVEL_OF_RISK.
    The last candidate, 101, accepts no branch at all (e.g. if incorrect branches with BS = 100 prevent
    reaching the desired confidence).
    Returns nan if the confidence is undefined, i.e. if there are no incorrect branches."""
    support_values = sorted(v for v in set(df[SUPPORT]) if v == v) + [101]
    for support_value in support_values:
        value = get_stats(df, support_value)["confidence"]
        if value != value:
            continue
        if 1 - value <= LEVEL_OF_RISK:
            return support_value
    return float("nan")


def get_support_stats(df):
    values = {}
    supports = df[df[SUPPORT] == df[SUPPORT]][SUPPORT]
    if len(supports) == 0:
        for name in ["mean", "q1", "q2", "q3", "min", "max"]:
            values[name + "_support"] = float("nan")
        return values
    values["mean_support"] = np.mean(supports)
    values["q1_support"] = np.quantile(supports, 0.25)
    values["q2_support"] = np.quantile(supports, 0.5)
    values["q3_support"] = np.quantile(supports, 0.75)
    values["min_support"] = min(supports)
    values["max_support"] = max(supports)
    return values


def get_meta_df(df):
    support_values = sorted(v for v in set(df[SUPPORT]) if v == v)
    return pd.DataFrame([get_stats(df, support_value) for support_value in support_values])


def get_bucket_borders():
    """Overlapping difficulty buckets of width 0.02 with step size 0.01: [0.00, 0.02), [0.01, 0.03), ..."""
    borders = []
    step_size = 0.01
    radius = 0.01
    current_difficulty = radius
    while current_difficulty < 1:
        borders.append((round(current_difficulty - radius, 2), round(current_difficulty + radius, 2), round(current_difficulty, 2)))
        current_difficulty = round(current_difficulty + step_size, 2)
    return borders


def zero_ratios(df, truth_available):
    ratios = {}
    all = len(df)
    ratios["num_branches"] = all
    ratios["zero_ratio"] = len(df[df["zero"] == True]) / all
    if not truth_available:
        return ratios
    ratios["ratio_correct_zero"] = len(df[(df["inTrue"] == True) & (df["zero"] == True)]) / all
    ratios["ratio_correct_nonzero"] = len(df[(df["inTrue"] == True) & (df["zero"] == False)]) / all
    ratios["ratio_incorrect_zero"] = len(df[(df["inTrue"] == False) & (df["zero"] == True)]) / all
    ratios["ratio_incorrect_nonzero"] = len(df[(df["inTrue"] == False) & (df["zero"] == False)]) / all
    return ratios


def dataset_thresholds(df):
    """Distribution of per-dataset thresholds. Datasets without incorrect branches (no threshold defined) are excluded."""
    datasets = list(set(df["dataset"]))
    thresholds = [threshold(df[df["dataset"] == dataset]) for dataset in datasets]
    thresholds = [t for t in thresholds if t == t]
    stats = {}
    stats["n_datasets_threshold"] = len(thresholds)
    if len(thresholds) == 0:
        for name in ["mean", "q1", "q2", "q3", "min", "max"]:
            stats[name + "_dataset_threshold"] = float("nan")
        return stats
    stats["mean_dataset_threshold"] = np.mean(thresholds)
    stats["q1_dataset_threshold"] = np.quantile(thresholds, 0.25)
    stats["q2_dataset_threshold"] = np.quantile(thresholds, 0.5)
    stats["q3_dataset_threshold"] = np.quantile(thresholds, 0.75)
    stats["min_dataset_threshold"] = min(thresholds)
    stats["max_dataset_threshold"] = max(thresholds)
    return stats


def get_bucket_values(df, truth_available, fixed_threshold):
    values = zero_ratios(df, truth_available)

    if not truth_available:
        values.update(get_support_stats(df))
        return values

    predicts = list(df[SUPPORT].fillna(0) / 100.0)
    values["auc"] = roc_auc_score(list(df["inTrue"]), predicts)

    # general (pooled) threshold applied to this bucket
    for name, value in get_stats(df, fixed_threshold).items():
        values[name + "_fixed"] = value
    # difficulty-dependent threshold determined on this bucket
    for name, value in get_stats(df, threshold(df)).items():
        values[name + "_ind"] = value
    values.update(dataset_thresholds(df))

    correct_df = df[df["inTrue"] == True]
    incorrect_df = df[df["inTrue"] == False]
    for (suffix, sub_df) in [("", df), ("_correct", correct_df), ("_incorrect", incorrect_df)]:
        for name, value in get_support_stats(sub_df).items():
            values[name + suffix] = value
    values["ratio_correct"] = len(correct_df) / len(df)
    return values


def get_bucket_df(input_df, truth_available, fixed_threshold = None):
    """fixed_threshold: general threshold, required if truth_available."""
    bucket_values = []
    for (lower, upper, marker) in get_bucket_borders():
        df = input_df[(input_df[GROUP_BY] >= lower) & (input_df[GROUP_BY] < upper)]
        if len(df) == 0:
            continue
        current_values = get_bucket_values(df, truth_available, fixed_threshold)
        current_values[GROUP_BY] = marker
        bucket_values.append(current_values)
    return pd.DataFrame(bucket_values)


c = {"" : "dodgerblue",
    "threshold" : "grey",
    "confidence" : "navy",
    "power" : "cyan",
    "precision" : "crimson",
    "incorrect_zero": "cyan",
    "correct_zero": "gold",
    "correct_nonzero": "darkgoldenrod",
    "incorrect_nonzero": "navy"}


def add_fancy_legend():
    ax = plt.gca()
    box = ax.get_position()
    ax.set_position([box.x0, box.y0 - box.height * 0.05, box.width, box.height * 0.95])
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.1), ncol=5)


def plot_prop(prop, bucket_df, plots_dir):
    plt.figure(figsize=(9, 6))
    plt.scatter(bucket_df[GROUP_BY], bucket_df[prop], s = 10, label = prop)
    plt.plot(bucket_df[GROUP_BY], bucket_df[prop])
    plt.xlabel(GROUP_BY)
    if prop == "auc":
        plt.gca().set_ylim(-0.05, 1.05)
    plt.ylabel(prop)
    plt.savefig(os.path.join(plots_dir, prop + ".png"))
    plt.close()


def plot_all_ratios(bucket_df, plots_dir):
    plt.figure(figsize=(9, 6))
    for key, label in [("correct_zero", "correct & zero"), ("correct_nonzero", "correct & non-zero"),
                       ("incorrect_zero", "incorrect & zero"), ("incorrect_nonzero", "incorrect & non-zero")]:
        plt.scatter(bucket_df[GROUP_BY], bucket_df["ratio_" + key], s = 10, color = c[key], label = label)
        plt.plot(bucket_df[GROUP_BY], bucket_df["ratio_" + key], color = c[key])
    add_fancy_legend()
    plt.xlabel(GROUP_BY)
    plt.ylabel("branch ratio")
    plt.savefig(os.path.join(plots_dir, "all_ratios.png"))
    plt.close()


def plot_zero_ratio(bucket_df, plots_dir):
    plt.figure(figsize=(9, 6))
    plt.scatter(bucket_df[GROUP_BY], bucket_df["zero_ratio"], s = 10, color = c[""], label = "zero-branches")
    plt.plot(bucket_df[GROUP_BY], bucket_df["zero_ratio"], color = c[""])
    plt.xlabel(GROUP_BY)
    plt.ylabel("ratio")
    plt.gca().set_ylim(-0.05, 1.05)
    add_fancy_legend()
    plt.savefig(os.path.join(plots_dir, "zero_ratio.png"))
    plt.close()


def plot_supports_fancy(bucket_df, plots_dir):
    """Solid line: median, dashed coloured line: mean, grey dashed lines: min and max, area: interquartile range."""
    plt.figure(figsize=(9, 6))
    plt.plot(bucket_df[GROUP_BY], bucket_df["max_support"], color = "grey", linestyle = "--")
    plt.plot(bucket_df[GROUP_BY], bucket_df["min_support"], color = "grey", linestyle = "--")
    plt.fill_between(bucket_df[GROUP_BY], bucket_df["q1_support"], bucket_df["q3_support"], color = c[""], alpha = 0.2)
    plt.plot(bucket_df[GROUP_BY], bucket_df["q2_support"], color = c[""])
    plt.plot(bucket_df[GROUP_BY], bucket_df["mean_support"], color = c[""], linestyle = "--")
    plt.gca().set_ylim(-5, 105)
    plt.xlabel(GROUP_BY)
    plt.ylabel("BS support")
    plt.savefig(os.path.join(plots_dir, "supports_fancy.png"))
    plt.close()


def plot_dataset_threshold_fancy(bucket_df, plots_dir):
    """Solid line: median, dashed line: mean, grey dashed lines: min and max, area: interquartile range."""
    plt.figure(figsize=(9, 6))
    plt.plot(bucket_df[GROUP_BY], bucket_df["max_dataset_threshold"], color = "grey", linestyle = "--")
    plt.plot(bucket_df[GROUP_BY], bucket_df["min_dataset_threshold"], color = "grey", linestyle = "--")
    plt.fill_between(bucket_df[GROUP_BY], bucket_df["q1_dataset_threshold"], bucket_df["q3_dataset_threshold"], color = "grey", alpha = 0.2)
    plt.plot(bucket_df[GROUP_BY], bucket_df["q2_dataset_threshold"], color = "grey")
    plt.plot(bucket_df[GROUP_BY], bucket_df["mean_dataset_threshold"], color = "grey", linestyle = "--")
    plt.gca().set_ylim(-5, 105)
    plt.xlabel(GROUP_BY)
    plt.ylabel("dataset-individual threshold")
    plt.savefig(os.path.join(plots_dir, "dataset_thresholds_confidence.png"))
    plt.close()


def plot_ind_thresholds(bucket_df, plots_dir, t):
    plt.figure(figsize=(9, 6))
    plt.scatter(bucket_df[GROUP_BY], bucket_df["threshold_ind"] / 100, color = c["threshold"], s = 10, label = "threshold")
    plt.plot(bucket_df[GROUP_BY], bucket_df["threshold_ind"] / 100, color = c["threshold"])
    plt.scatter(bucket_df[GROUP_BY], bucket_df["power_ind"], s = 10, color = c["power"], label = "power")
    plt.plot(bucket_df[GROUP_BY], bucket_df["power_ind"], color = c["power"])
    plt.scatter(bucket_df[GROUP_BY], bucket_df["precision_ind"], s = 10, color = c["precision"], label = "precision")
    plt.plot(bucket_df[GROUP_BY], bucket_df["precision_ind"], color = c["precision"])
    plt.gca().set_ylim(-0.05, 1.05)
    add_fancy_legend()
    plt.xlabel(GROUP_BY)
    plt.axhline(y = t / 100, color ='grey', linestyle='--')
    plt.text(-0.06, (t/100) + 0.01, str(int(t)))
    plt.savefig(os.path.join(plots_dir, "thresholds_confidence.png"))
    plt.close()


def plot_fixed_threshold(bucket_df, plots_dir):
    plt.figure(figsize=(9, 6))
    for stat in ["confidence", "power", "precision"]:
        plt.scatter(bucket_df[GROUP_BY], bucket_df[stat + "_fixed"], s = 10, color = c[stat], label = stat)
        plt.plot(bucket_df[GROUP_BY], bucket_df[stat + "_fixed"], color = c[stat])
    plt.gca().set_ylim(-0.05, 1.05)
    add_fancy_legend()
    plt.xlabel(GROUP_BY)
    plt.savefig(os.path.join(plots_dir, "threshold_fixed_confidence.png"))
    plt.close()


def plot_confidence(big_meta_df, plots_dir, t):
    """Pooled confidence as a function of the threshold, with the chosen threshold t."""
    plt.figure(figsize=(9, 6))
    plt.plot(big_meta_df["threshold"], big_meta_df["confidence"])
    plt.xlabel("threshold")
    plt.ylabel("confidence")
    if t == t:
        plt.axvline(x = t, color ='grey', linestyle='--')
        plt.text(t + 1 , -0.03, str(int(t)))
    plt.axhline(y = 1 - LEVEL_OF_RISK, color ='grey', linestyle='--')
    plt.gca().set_ylim(-0.05, 1.05)
    plt.savefig(os.path.join(plots_dir, "confidence.png"))
    plt.clf()
    plt.close()
