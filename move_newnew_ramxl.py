import os
import shutil
import pandas as pd

df = pd.read_csv("data_new/treebase/gap_percentage.csv")
undef_seq_ds = []
for _,row in df.iterrows():
    if row["incomparable_taxa"] != 0:
        undef_seq_ds.append(row["dataset"])




for cat in ["sim", "treebase"]:
    old_super_dir = os.path.join("data_new", cat, "raxml")
    new_super_dir = os.path.join("data_newnew", cat, "raxml")
    for ds in os.listdir(old_super_dir):
        if ds in undef_seq_ds:
            continue
        old_dir = os.path.join(old_super_dir, ds)
        new_dir = os.path.join(new_super_dir, ds)
        if not os.path.isdir(new_dir):
            os.makedirs(new_dir)
        for fn in os.listdir(old_dir):
            prefix = fn.split(".")[0]
            #if prefix in ["default_inference", "bootstrapping"]:
            #    shutil.copy(os.path.join(old_dir, fn), os.path.join(new_dir, fn))
            #elif prefix == "support_best_default":
            #    new_fn = ".".join(["support_best"] + fn.split(".")[1:])
            #    shutil.copy(os.path.join(old_dir, fn), os.path.join(new_dir, new_fn))
            if prefix == "support_best":
                new_fn = ".".join(["support_best_collapsed"] + fn.split(".")[1:])
                shutil.copy(os.path.join(old_dir, fn), os.path.join(new_dir, new_fn))

