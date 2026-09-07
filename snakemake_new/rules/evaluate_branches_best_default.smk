rule evaluate_branches_best_default:
    input:
        selection_stats = selection_stats_path,
        support_tree = best_default_support_prefix + ".raxml.support", 
    params:    
        support_metric = "sbs_Support_default",
        support_factor = "1", 
        true_tree = lambda wildcards: all_true_trees[wildcards.cat][wildcards.msa],
        best_tree = raxmlng_prefix + ".raxml.bestTree"
    output:
        branch_stats = best_default_branch_stats_path,
    script:
        "scripts/evaluate_branches.py"
