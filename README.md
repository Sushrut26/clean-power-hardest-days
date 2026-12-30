# Clean power's hardest days

A few weeks each year, sun and wind run short. This project finds those weeks in years of hourly weather, and the cheapest way for the US grid to get through them.

**[Read the paper (PDF)](paper/paper.pdf)** · **[Try the interactive page](https://claude.ai/artifact/V2wZjsWLpn5VA6txUivSxJ)** · [Reproduce the results](REPRODUCE.md)

![The interactive page: every short day in Texas, year by year](docs/screenshots/top.png)

## Findings

| Question | Answer |
| --- | --- |
| How clean should the grid get first? | About 90%. Going from 90% to 100% multiplies the cost by 2.5 to 4 |
| What is the best new power line? | Texas to the Southeast: $7 to $18 billion a year saved after paying for it |
| How much backup gas? | Spares of about 15% of peak demand cover every test year except the 2021 Texas freeze |
| What if half of Texas gas freezes again? | Spares would need to be about 80%, so making plants work in the cold matters more |
| Can data centers help? | Using 25% less for 88 hours a year makes one 4 to 7% cheaper to power |

The figures are for a grid that is 99% clean, except where the question says otherwise. They compare options. They are not an engineering plan.

## The evidence

### The last steps cost the most

![Cost of power by clean share](docs/figures/cost_of_clean.png)

### One line stands out

![Map of possible new lines](docs/screenshots/lines.png)

![Saving from the Texas to Southeast line by storage option](docs/figures/line_saving.png)

### Spare plants, and what breaks them

![Demand not served against spare gas capacity](docs/figures/spares.png)

### Flexible data centers

![Data center savings by depth of cut](docs/figures/data_center.png)

![Data center calculator](docs/screenshots/datacenter.png)

## The plan in five steps

![What to build, and in what order](docs/screenshots/plan.png)

## More

- [The paper](paper/paper.pdf): method, results, checks and limits
- [Claims and how each was tested](REVIEW.md)
- [Data sources and their terms](DATA.md)
- [Corrections](CORRECTIONS.md)

## License

Code: MIT. Text and results: CC BY 4.0. Input data keeps its own terms, listed in [DATA.md](DATA.md).
