import os
import shutil

src_super_dir = "data/sim/bootstrapping"
dst_super_dir = "data_reworked/sim/raxml"
files = ["bootstrap.raxml.bestModel",
"bootstrap.raxml.bestTree",
"bootstrap.raxml.bestTreeCollapsed",
"bootstrap.raxml.bootstraps",
"bootstrap.raxml.bootstraps.log",
"bootstrap.raxml.log",
"bootstrap.raxml.mlTrees",
"bootstrap.raxml.rba",
"bootstrap.raxml.reduced.phy",
"bootstrap.raxml.startTree",
"bootstrap.raxml.support"]

src_super_dir = "data/treebase/bootstrapping"
dst_super_dir = "data_reworked/treebase/raxml"

files_treebase = ["bootstrap.raxml.bootstraps",
"bootstrap.raxml.bootstraps.log",
"bootstrap.raxml.log",
"bootstrap.raxml.rba",
"bootstrap.raxml.reduced.phy",
"inference.raxml.bestModel",
"inference.raxml.bestTree",
"inference.raxml.bestTreeCollapsed",
"inference.raxml.inference.log",
"inference.raxml.log",
"inference.raxml.mlTrees",
"inference.raxml.rba",
"inference.raxml.reduced.phy",
"inference.raxml.startTree"]

files_treebase_2 = ["fbp.raxml.fbp.log",
"fbp.raxml.log",
"fbp.raxml.support"]

for d in os.listdir(src_super_dir):
    src_dir = os.path.join(src_super_dir, d)
    dst_dir = os.path.join(dst_super_dir, d)
    if not os.path.isdir(dst_dir):
        os.makedirs(dst_dir)
    for file_name in files_treebase_2:
        src = os.path.join(src_dir, file_name)
        if not os.path.isfile(src):
            continue
        dst = os.path.join(dst_dir, file_name)
        shutil.copy(src, dst)
        print(".")
    print(d)
