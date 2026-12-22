import os
import pandas as pd
from Bio import AlignIO
import numpy as np
from ete3 import Tree

def gap_percentage(aln):
    seqs = np.array([list(str(record.seq)) for record in aln])
    is_gap = ~np.isin(seqs, list("ACGT")) 
    return is_gap.mean() * 100


def incomparable_taxa(aln):
    names = [r.id for r in aln]
    seqs = np.array([list(str(r.seq).upper()) for r in aln])

    n_taxa = len(names)
    valid_chars = set("ACGT")
    comparables = [0 for _ in range(n_taxa)]
    all_gap_count = 0
    # Calculate pairwise p-distances
    for i in range(n_taxa):
        all_gap = np.all(np.isin(seqs[i], list(valid_chars)) == False)
        if all_gap:
            all_gap_count += 1
            continue
        for j in range(i + 1, n_taxa):
            comparable = (
                np.isin(seqs[i], list(valid_chars)) &
                np.isin(seqs[j], list(valid_chars))
            )
            n = comparable.sum()

            if n > 0:
                comparables[i] += 1
                comparables[j] += 1

    return (comparables.count(0), all_gap_count)

msa_dir = "data_new/treebase/msa/"
res = []
for dataset in os.listdir(msa_dir):
    emp_msa_path = os.path.join(msa_dir, dataset, "msa.fasta")
    if not os.path.isfile(emp_msa_path):
        continue
    emp_align = AlignIO.read(emp_msa_path, "fasta")
    p = gap_percentage(emp_align)
    i, a = incomparable_taxa(emp_align)
    if i != a:
        print(dataset)
        print(i)
        print(a)
    res.append([dataset.split(".")[0], p, i, a])

df = pd.DataFrame(res, columns = ["dataset", "gap_percentage", "incomparable_taxa", "all_gap_taxa"])
df.to_csv("data_new/treebase/gap_percentage.csv")


