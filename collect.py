import os
import pandas as pd


def collect_difficulties(label_dir, out_path, prefix):
    res = []
    for ds in os.listdir(label_dir):
        res_file = os.path.join(label_dir, ds, prefix + ".csv")
        if not os.path.isfile(res_file):
            print(ds, "label missing")
            continue
        difficult = pd.read_csv(res_file)["difficulty"].iloc[0]
        res.append([ds, difficult])
    df = pd.DataFrame(res, columns = ["dataset", "difficulty"])
    df.to_csv(out_path)


def collect_stats(super_dir, out_path):
    big_df = pd.DataFrame()
    cnt = 0
    for ds in os.listdir(super_dir):
        print(ds)
        ds_name = ds.split(".")[0]
        res_file = os.path.join(super_dir, ds)
        if not os.path.isfile(res_file):
            print(ds_name, "stats missing")
            continue
        ds_df = pd.read_csv(res_file)
        if "sbs_Support_default" in ds_df.columns:
            ds_df = ds_df.rename(columns = {"sbs_Support_default" : "sbs_Support"})
        ds_df["dataset"] = pd.Series([ds_name for x in range(len(ds_df.index))])
        big_df = pd.concat([big_df, ds_df], axis=0)
        cnt += 1
    print(cnt)
    big_df.to_csv(out_path)

base_dir = "data_newnew"
cats = ["sim", "treebase"]


for cat in cats:
    label_dir = os.path.join(base_dir, cat, "difficulty_labels")
    out_path = os.path.join(base_dir, cat, "difficulty_labels.csv")
    collect_difficulties(label_dir, out_path, "labelGen")
    
    label_dir = os.path.join(base_dir, cat, "difficulty_labels_nodup")
    out_path = os.path.join(base_dir, cat, "difficulty_labels_nodup.csv")
    collect_difficulties(label_dir, out_path, "difficulty_label")

    stats_dir = os.path.join(base_dir, cat, "selection_stats")
    out_path = os.path.join(base_dir, cat, "selection_stats.csv")
    collect_stats(stats_dir, out_path)

    stats_dir = os.path.join(base_dir, cat, "best_branch_stats")
    out_path = os.path.join(base_dir, cat, "standard.csv")
    collect_stats(stats_dir, out_path)

    stats_dir = os.path.join(base_dir, cat, "best_branch_stats_collapsed")
    out_path = os.path.join(base_dir, cat, "collapsed.csv")
    collect_stats(stats_dir, out_path)
    


