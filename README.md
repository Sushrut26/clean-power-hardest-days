# Clean power's hardest days

A free, open look at the few weeks each year when sun and wind run short, and the cheapest way for the US grid to get through them.

**Status: not peer reviewed.** An independent rebuild in PyPSA matches the main results (see below), but no outside expert has checked this work yet. If you know this field, please try to break it: start with [REVIEW.md](REVIEW.md).

Sushrut Khirwadkar directed the project. Claude, an AI model made by Anthropic, wrote the code, ran the models and wrote the text.

## What it finds

1. Get to about 90% clean first. Going from 90% to 100% multiplies the cost by 2.5 to 4.
2. Keep gas plants for the hard weeks, plus some spares, and make sure they work in the cold.
3. Ask data centers to turn down in the worst hours. Using 25% less for an average of 88 hours a year makes one 4 to 7% cheaper to power.
4. Join the regions. The best big new line runs from Texas to the Southeast.
5. Decide on long batteries and nuclear last.

The model tested each step, not the order. The order is a judgement.

## Run it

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

## What is here

- `model/link4.py`: 11 regions, priced power lines, existing lines, reactors and dams, long batteries
- `model/link6.py`, `model/exam.py`: size a plan on three weather years, then run it through a fourth
- `model/cold.py`: the same surprise years, with some gas plants broken down
- `model/ops.py`: run a grid day by day with only a few days of forecast
- `model/verify_pypsa.py`: the independent rebuild
- `model/dc.c`: one grid at a time, with or without a data center that can turn down (`DEPTH` sets how far)
- `results/`: the results behind the published numbers, and the PyPSA check
- `DATA.md`: where every input comes from, and its license

## Corrections

- 29 December 2026: the first version said data centers that "pause" for up to 88 hours a year cost 17 to 26% less to power. That assumed they can drop to zero. Real tests so far are closer to a 25% cut, which saves 4 to 7%. Both are now in `results/data-center-cuts.txt`.

## License

Code: MIT. Text and results: CC BY 4.0. Input data keeps its own terms, listed in [DATA.md](DATA.md).
