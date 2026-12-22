rule selection_stats:
    input:
        best_tree = raxmlng_prefix + ".raxml.bestTree",
        msa_nodup = msa_nodup_path,
    params:
        msa = lambda wildcards: msas[wildcards.cat][wildcards.msa],
    output:
        selection_stats = selection_stats_path,
    script:
        "scripts/selection_stats.py"
