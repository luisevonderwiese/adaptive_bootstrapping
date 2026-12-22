import os
import pandas as pd
from Bio import AlignIO
from ete3 import Tree
from collapse import zero_threshold

treepath = snakemake.input.best_tree
msapath = snakemake.params.msa
msa_nodup_path = snakemake.input.msa_nodup
outpath = snakemake.output.selection_stats

original_align  = AlignIO.read(msapath, "fasta")
align = AlignIO.read(msa_nodup_path, "phylip-relaxed")
dedup_effect = (len(original_align) - len(align)) / len(original_align)
lengths = []
undef_seq = 0
allowed_set = set(['A', 'C', 'G', 'T'])

for record in original_align:
    seq_str = str(record.seq)
    seq_str = ''.join([c for c in seq_str if c in allowed_set])
    if len(seq_str) == 0:
        undef_seq += 1

for record in align:
    seq_str = str(record.seq)
    allowed_set = set(['A', 'C', 'G', 'T'])
    seq_str = ''.join([c for c in seq_str if c in allowed_set])
    lengths.append(len(seq_str))
    if len(seq_str) == 0:
        undef_seq += 1

avg_seq_len = sum(lengths) / len(lengths)
size = len(align)
seq_len = align.get_alignment_length()

threshold = zero_threshold(avg_seq_len) 
max_brlen = 0
zero_branches = 0
internal_branches = 0
t = Tree(treepath)

for node in t.iter_descendants():
    brlen = node.dist
    max_brlen = max(max_brlen, brlen)
    if not node.is_leaf():
        internal_branches += 1
        if brlen <= threshold:
            zero_branches += 1


df = pd.DataFrame([[size, seq_len, avg_seq_len, max_brlen, zero_branches / internal_branches, dedup_effect, undef_seq]], \
        columns = ["size", "seq_len", "avg_seq_len", "max_brlen", "r_z", "dedup_effect", "undef_seq"])

df.to_csv(outpath)



