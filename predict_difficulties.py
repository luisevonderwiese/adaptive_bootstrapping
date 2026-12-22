import os
import pandas as pd
import subprocess

from pypythia.prediction import predict_difficulty
from pypythia.raxmlng import RAxMLNG
import pathlib

def predict(msa_path, rax):
    print(msa_path)
    msa = pathlib.Path(msa_path)
    return predict_difficulty(msa, raxmlng = rax)

rax = pathlib.Path("./snakemake_newnew/bin/raxml-ng")


for data_type in ["treebase", "sim"]:
    data_dir = os.path.join("data_newnew", data_type)
    msa_dir = os.path.join(data_dir, "msa_nodup")
    difficulties = []
    for ds in os.listdir(msa_dir):
        if not ds.endswith(".phy"):
            continue
        msa_path = os.path.join(msa_dir, ds)
        try:
            difficulties.append([ds.split(".")[0], predict(msa_path, rax)])
        except Exception as e:
            print(e)
            continue
    df = pd.DataFrame(difficulties, columns=["dataset", "difficulty_prediction"])
    df.to_csv(os.path.join(data_dir, "difficulty_prediction_nodup.csv"))

