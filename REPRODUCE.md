# Reproduce the results

Needs Python 3 and about 4 GB of memory. All the data for these two commands is in `data/`. Run them from this folder.

    pip install numpy pandas scipy pypsa "highspy[extras]"

    # the original model: 2021 weather, 99% clean, no new line (expect "bn": 506.2)
    DT=3 python3 model/link4.py data/east data/south data/fleet.nuc my-run.txt 2021 0.99 base

    # the same grid rebuilt in PyPSA (expect 506.4)
    python3 -W ignore model/verify_pypsa.py data/east data/south data/fleet.nuc my-check.txt 2021 4 base

Replace `base` with `SE-TX@20` to add a 20 GW line from Texas to the Southeast. Each run takes one to three minutes. Both programs write their results to the text file you name.

    # all four weather years, then both models side by side
    cd model && ./verify.sh ../data/east ../data/south ../data/fleet.nuc ../my-check.txt 4 base SE-TX@20 TX-MISO@20 && cd ..
    python3 model/compare.py results/lines-4hour.txt my-check.txt report.txt

The surprise-year test with half of Texas gas out in the February 2021 freeze (expect `short_gwh` 741.5, then 0 with 50 GW more in Texas; under a minute):

    python3 model/cold.py data/east data/south data/fleet.nuc results/plans-4hour.txt my-cold.txt 5 .7 0 1 freeze 2021 0.2 0,50

One grid at a time, every clean share (yearly cost in dollars per MWh is the fifth column):

    gcc -O3 -march=native -o grid model/dc.c -lm
    PR=$(python3 -c "import sys;sys.path.insert(0,'model');import prices as P;print(P.env(['Texas (ERCOT)']))") ./grid Texas "Texas (ERCOT):1" 0 > my-grid.txt

To add a data center, change the last `0` to `1` and put `DEPTH=0.25` before `./grid` (it may give up at most 25% of its power in any hour; `1` lets it drop to zero).

## Figures and screenshots

    python3 model/figures.py results <page data folder> docs/figures my-log.txt

The cost-of-clean-power figure reads the data files of the interactive page. `model/shots.py` takes the screenshots from a local copy of that page.

## What is in the repository

- `model/link4.py`: 11 regions, priced power lines, existing lines, reactors and dams, long batteries
- `model/link6.py`, `model/exam.py`: size a plan on three weather years, then run it through a fourth
- `model/cold.py`: the same surprise years, with some gas plants broken down
- `model/ops.py`: run a grid day by day with only a few days of forecast
- `model/verify_pypsa.py`: the independent rebuild
- `model/dc.c`: one grid at a time, with or without a data center that can turn down (`DEPTH` sets how far)
- `results/`: the results behind the published numbers, and the PyPSA check
- `DATA.md`: where every input comes from, and its license
- `paper/`: the paper, as PDF and LaTeX source
