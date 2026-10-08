import os
import pandas as pd

data_type = "treebase"
msa_dir = os.path.join("data_new", data_type, "msa")
nodup_msa_dir = os.path.join("data_new", data_type, "msa_nodup")
outpath = os.path.join("data_new", data_type, "dedup_effect.csv")
res = []
for msa in os.listdir(msa_dir):
    msa_path = os.path.join(msa_dir, msa, "msa.fasta")
    if not os.path.isfile(msa_path):
        continue
    with open(msa_path, "r") as infile:
        msa_string = infile.read()
    taxa = msa_string.count(">")
    nodup_msa_path = os.path.join(nodup_msa_dir, msa)
    if not os.path.isfile(nodup_msa_path):
        continue
    with open(nodup_msa_path, "r") as infile:
        msa_string = infile.readlines()[0]
    nodup_taxa = int(msa_string.split(" ")[1])
    effect = taxa - nodup_taxa
    print(effect)
    relative_effect = effect / taxa
    res.append([msa.split(".")[0], effect, relative_effect])
df = pd.DataFrame(res, columns = ["dataset", "effect", "relative_effect"])
df.to_csv(outpath)
