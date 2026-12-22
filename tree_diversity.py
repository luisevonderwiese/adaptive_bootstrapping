import itertools
import os
import pandas as pd
from ete3 import Tree

def rf_dist(t1, t2):
    res = t1.robinson_foulds(t2, unrooted_trees=True)
    return res[0] / res[1]

def diversity_stats(log_file_path):
    with open(log_file_path, "r") as log_file:
        lines = log_file.readlines()
    n_unique = float("nan")
    avg_rf = float("nan")
    for line in lines:
        if line.startswith("Number of unique topologies in this tree set:"):
            n_unique = int(line.split(": ")[1])
        elif line.startswith("Average relative RF distance in this tree set:"):
            avg_rf = float(line.split(": ")[1])
    return [n_unique, avg_rf]


base_dir = "data_newnew"

def ml_tree_diverstity(data_type):
    super_dir = os.path.join(base_dir, data_type, "difficulty_labels_nodup")
    res = []
    for dataset in os.listdir(super_dir):
        log_file_path = os.path.join(super_dir, dataset, "difficulty_label.rfdist.raxml.log")
        if not os.path.isfile(log_file_path):
            continue
        res.append([dataset] + diversity_stats(log_file_path))
        print(dataset)

    df = pd.DataFrame(res, columns = ["dataset", "number_unique", "avg_rf_dist"])
    df.to_csv(os.path.join(base_dir, data_type, "ml_tree_diversity.csv"))



def bs_tree_diverstity(data_type):
    super_dir = os.path.join(base_dir, data_type, "raxml")
    res = []
    for dataset in os.listdir(super_dir):
        log_file_path = os.path.join(super_dir, dataset, "bootstrapping.rfdist.raxml.log")
        if not os.path.isfile(log_file_path):
            continue
        res.append([dataset] + diversity_stats(log_file_path))
        print(dataset)
        
    df = pd.DataFrame(res, columns = ["dataset", "number_unique", "avg_rf_dist"])
    df.to_csv(os.path.join(base_dir, data_type, "bs_tree_diverstiy.csv"))

ml_tree_diverstity("treebase")
ml_tree_diverstity("sim")
bs_tree_diverstity("treebase")
bs_tree_diverstity("sim")

