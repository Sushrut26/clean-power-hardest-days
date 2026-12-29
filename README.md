# Clean power's hardest days

A free, open look at the few weeks each year when sun and wind run short, and the cheapest way for the US grid to get through them.

**Status: not peer reviewed.** An independent rebuild in PyPSA matches the main results (see below), but no outside expert has checked this work yet. If you know this field, please try to break it: start with [REVIEW.md](REVIEW.md).

Sushrut Khirwadkar directed the project. Claude, an AI model made by Anthropic, wrote the code, ran the models and wrote the text.

## What it finds

1. Get to about 90% clean first. Going from 90% to 100% multiplies the cost by 2.5 to 4.
2. Keep gas plants for the hard weeks, plus some spares.
3. Ask data centers to pause in the worst hours.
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

One grid at a time, every clean share (yearly cost in dollars per MWh is the fifth column):

    gcc -O3 -march=native -o grid model/dc.c -lm
    PR=$(python3 -c "import sys;sys.path.insert(0,'model');import prices as P;print(P.env(['Texas (ERCOT)']))") ./grid Texas "Texas (ERCOT):1" 0

## What is here

- `model/link4.py`: 11 regions, priced power lines, existing lines, reactors and dams, long batteries
- `model/link6.py`, `model/exam.py`: size a plan on three weather years, then run it through a fourth
- `model/ops.py`: run a grid day by day with only a few days of forecast
- `model/verify_pypsa.py`: the independent rebuild
- `model/dc.c`: one grid at a time, with or without a data center that can pause
- `results/`: the results behind the published numbers, and the PyPSA check
- `DATA.md`: where every input comes from, and its license

## License

Code: MIT. Text and results: CC BY 4.0. Input data keeps its own terms, listed in [DATA.md](DATA.md).
