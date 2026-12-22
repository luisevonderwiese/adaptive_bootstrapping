import os
import pandas as pd
import numpy as np

import evaluation_util as util


def load_data(super_dir, data_type, setup):
    filter_zero = (setup.split("_")[1] == "collapsed")
    setup = setup.split("_")[3]
    input_df = pd.read_csv(os.path.join(super_dir, "datasets.csv"), index_col = 0)
    data_dir = os.path.join(super_dir, data_type)
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, setup + ".csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "difficulty_labels_nodup.csv"), index_col=0), on = "dataset", how = "inner")
    input_df = input_df.merge(pd.read_csv(os.path.join(data_dir, "selection_stats.csv"), index_col=0), on = "dataset", how = "inner")
    # Support values are always mapped on the uncollapsed ML tree, so no branch is marked as collapsed.
    # The collapsed setup is realized by removing the zero-branches of the reference tree below.
    #assert (input_df["collapsed"] == False).all()
    if filter_zero:
        input_df = input_df[input_df["zero"] == False]
    return input_df


def bucket_interval(center):
    return f"[{center - 0.01:.2f}, {center + 0.01:.2f})"


def as_int(value):
    """Thresholds are whole BS values; keeps nan (undefined) as is."""
    return int(value) if value == value else value


def report_numbers(input_df, bucket_df, setup, data_type, general_threshold = None):
    """Prints the numbers from this script that are cited in the manuscript.
    general_threshold: pooled confidence-based threshold (simulated data only, None for empirical data)."""
    standard = (setup == "ref_standard_rep_standard")
    if standard:
        if data_type == "sim":
            print("Number of datasets with difficulty > 0.75:", len(set(input_df[input_df["difficulty"] > 0.75]["dataset"])))
            print("Maximum difficulty:", max(input_df["difficulty"]))
        print("Mean BS of non-zero branches:", round(np.nanmean(input_df[input_df["zero"] == False]["sbs_Support"]), 1))
        print("Mean BS of zero-branches:", round(np.nanmean(input_df[input_df["zero"] == True]["sbs_Support"]), 1))
        corr, _ = util.difficulty_zero_corr(input_df)
        print("Pearson correlation of difficulty and zero-ratio:", round(corr, 3))

    if general_threshold is None:
        return

    print(f"General threshold (BS >= t) for confidence, level of risk {util.LEVEL_OF_RISK}:", as_int(general_threshold))
    b = bucket_df.set_index("difficulty")
    cf, pw, pr = "confidence_fixed", "power_fixed", "precision_fixed"
    print("AUC: min", round(b["auc"].min(), 3), "in", bucket_interval(b["auc"].idxmin()))
    print("Confidence (general threshold): min", round(b[cf].min(), 3), "in", bucket_interval(b[cf].idxmin()),
          "| >= 0.995 from bucket", bucket_interval(b.index[b[cf] >= 0.995].min()), "on")
    print("Precision (general threshold): min", round(b[pr].min(), 3), "in", bucket_interval(b[pr].idxmin()))
    if not standard:
        return

    print("Share of incorrect branches in", bucket_interval(0.76), ":", round(1 - b.loc[0.76, "ratio_correct"], 3))
    print("Power (general threshold): min", round(b[pw].min(), 3), "in", bucket_interval(b[pw].idxmin()))
    ti = b["threshold_ind"]
    medium = ti[ti.index < 0.5]
    print("Difficulty-dependent threshold: for centers < 0.5 between", as_int(medium.min()), "in", bucket_interval(medium.idxmin()),
          "and", as_int(medium.max()), "in", bucket_interval(medium.idxmax()),
          "| overall min", as_int(ti.min()), "in", bucket_interval(ti.idxmin()))
    iqr = b["q3_dataset_threshold"] - b["q1_dataset_threshold"]
    c = iqr.idxmax()
    print("Per-dataset thresholds: maximum interquartile range", iqr.max(), "in", bucket_interval(c),
          "from", b.loc[c, "q1_dataset_threshold"], "to", b.loc[c, "q3_dataset_threshold"])
    print("Share of incorrect non-zero branches among all branches: max over buckets", round(b["ratio_incorrect_nonzero"].max(), 3))


super_dir = "data_newnew"

for setup in ["ref_standard_rep_standard", "ref_collapsed_rep_collapsed"]:
    for data_type in ["treebase", "sim"]:
        print(data_type, setup)
        plots_dir = os.path.join(super_dir, "plots", setup, data_type)
        if not os.path.isdir(plots_dir):
            os.makedirs(plots_dir)

        input_df = load_data(super_dir, data_type, setup)

        if data_type == "treebase":
            general_threshold = None
            bucket_df = util.get_bucket_df(input_df, truth_available = False)
        elif data_type == "sim":
            general_threshold = util.threshold(input_df)
            util.plot_confidence(util.get_meta_df(input_df), plots_dir, general_threshold)
            bucket_df = util.get_bucket_df(input_df, truth_available = True, fixed_threshold = general_threshold)

        report_numbers(input_df, bucket_df, setup, data_type, general_threshold)

        if setup == "ref_standard_rep_standard":
            util.plot_prop("num_branches", bucket_df, plots_dir)
            util.plot_zero_ratio(bucket_df, plots_dir)

        util.plot_supports_fancy(bucket_df, plots_dir)

        if data_type == "sim":
            util.plot_prop("auc", bucket_df, plots_dir)
            util.plot_fixed_threshold(bucket_df, plots_dir)
            util.plot_ind_thresholds(bucket_df, plots_dir, general_threshold)
            util.plot_dataset_threshold_fancy(bucket_df, plots_dir)
            util.plot_all_ratios(bucket_df, plots_dir)
            util.plot_prop("ratio_correct", bucket_df, plots_dir)
        print("--------------------------------------------------")
    print("======================================================")
