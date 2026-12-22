"""Moves the stale per-dataset result CSVs reported by check_stale.py from data_newnew/ to data_stale/.
 
Usage (from the directory containing data_newnew and the stale_*.txt lists written by check_stale.py):
    python3 move_stale.py            # dry run: only shows what would be moved
    python3 move_stale.py --apply    # moves the files and appends each move to data_stale/moved_files.tsv
    python3 move_stale.py --undo     # moves all files listed in data_stale/moved_files.tsv back
 
Only the CSVs in best_branch_stats*/ are moved, since these are what collect_newnew.py picks up.
The directory structure is kept (data_newnew/<cat>/<setup>/<ds>.csv -> data_stale/<cat>/<setup>/<ds>.csv).
Existing files are never overwritten: if the target exists, a numbered suffix is added.
"""
import os
import sys
import shutil
from datetime import datetime
 
base = "data_newnew"
stale_base = "data_stale"
log_path = os.path.join(stale_base, "moved_files.tsv")
cats = ["treebase", "sim"]
stats_dirs = ["best_branch_stats", "best_branch_stats_collapsed"]
 
 
def free_target(path):
    """path itself if it does not exist yet, else path with the first free numbered suffix."""
    if not os.path.exists(path):
        return path
    root, ext = os.path.splitext(path)
    i = 1
    while os.path.exists(f"{root}.{i}{ext}"):
        i += 1
    return f"{root}.{i}{ext}"
 
 
def read_stale_list(cat, stats_dir):
    list_path = f"stale_{cat}_{stats_dir}.txt"
    if not os.path.isfile(list_path):
        return None
    entries = []
    with open(list_path) as f:
        for line in f:
            line = line.rstrip("\n")
            if line:
                ds, _, reasons = line.partition("\t")
                entries.append((ds, reasons))
    return entries
 
 
def move(apply):
    planned = []
    for cat in cats:
        for stats_dir in stats_dirs:
            entries = read_stale_list(cat, stats_dir)
            if entries is None:
                print(f"{cat} {stats_dir}: no list stale_{cat}_{stats_dir}.txt found (run check_stale.py first), skipped")
                continue
            missing = 0
            for ds, reasons in entries:
                src = os.path.join(base, cat, stats_dir, ds + ".csv")
                if not os.path.isfile(src):
                    missing += 1
                    continue
                planned.append((src, os.path.join(stale_base, cat, stats_dir, ds + ".csv"), reasons))
            print(f"{cat} {stats_dir}: {len(entries)} listed, {len(entries) - missing} to move"
                  + (f", {missing} already gone" if missing else ""))
 
    if not apply:
        for src, dst, reasons in planned[:10]:
            print(f"   would move {src} -> {dst}   ({reasons})")
        if len(planned) > 10:
            print(f"   ... and {len(planned) - 10} more")
        print(f"Dry run: nothing moved. Run with --apply to move {len(planned)} files.")
        return
 
    os.makedirs(stale_base, exist_ok = True)
    new_log = not os.path.isfile(log_path)
    with open(log_path, "a") as log:
        if new_log:
            log.write("time\tfrom\tto\treasons\n")
        for src, dst, reasons in planned:
            dst = free_target(dst)
            os.makedirs(os.path.dirname(dst), exist_ok = True)
            shutil.move(src, dst)
            log.write(f"{datetime.now().isoformat(timespec='seconds')}\t{src}\t{dst}\t{reasons}\n")
    print(f"Moved {len(planned)} files to {stale_base}/, log: {log_path}")
 
 
def undo():
    if not os.path.isfile(log_path):
        print(f"No log {log_path} found, nothing to undo.")
        return
    with open(log_path) as f:
        rows = [line.rstrip("\n").split("\t") for line in f][1:]
    restored, skipped = 0, 0
    remaining = []
    for row in rows:
        if len(row) < 3:
            continue
        _, src, dst = row[:3]
        if os.path.isfile(dst) and not os.path.exists(src):
            os.makedirs(os.path.dirname(src), exist_ok = True)
            shutil.move(dst, src)
            restored += 1
        else:
            skipped += 1
            remaining.append(row)
            print(f"   not restored (original location occupied or stale copy missing): {src}")
    with open(log_path, "w") as f:
        f.write("time\tfrom\tto\treasons\n")
        for row in remaining:
            f.write("\t".join(row) + "\n")
    print(f"Restored {restored} files, {skipped} not restored.")
 
 
if __name__ == "__main__":
    if "--undo" in sys.argv:
        undo()
    else:
        move(apply = "--apply" in sys.argv)
 
