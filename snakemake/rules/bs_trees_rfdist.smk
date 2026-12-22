rule bs_trees_rfdist:
    input:
        bootstraps = bootstrapping_prefix + ".raxml.bootstraps",
    output:
        rfdists = bs_trees_rfdist_path,
    params:
        prefix  = bs_trees_rfdist_prefix,
    log:
        cmdlog = bs_trees_rfdist_prefix + ".raxml.cmdlog",
    threads: 8
    resources:
        mem_mb = 4000,
        disk_mb = 4000,
        run_time = 480,
    shell:
        "./bin/raxml-ng --rfdist {input.bootstraps} "
        "--prefix {params.prefix} "
        "--seed 2 "
        "--threads 8 "
        "--redo "
        "> {log.cmdlog} "

