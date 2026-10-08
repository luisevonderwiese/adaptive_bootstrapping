rule collapse_bootstrapping_trees_noadp:
    input:
        trees = bootstrapping_noadp_prefix + ".raxml.bootstraps",
        selection_stats = selection_stats_path,
    output:
        trees_collapsed = bootstrapping_noadp_prefix + ".raxml.bootstrapsCollapsedStrict"
    script:
        "scripts/collapse_trees.py"
