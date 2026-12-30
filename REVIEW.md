# Please try to break this

These are the claims that matter most, how each was tested, and where we think it is weakest.

| Claim | Tested by | Where to push |
| --- | --- | --- |
| A 20 GW Texas to Southeast line saves about $17.8 billion a year at 99% clean with 4-hour batteries | Our model and PyPSA, four weather years, seven stress tests | The Southeast wind record rests on one small site. Existing solar, wind and gas plants are left out. Each region is a single point |
| With cheap 100-hour batteries that falls to between $7 and $13 billion | Three storage prices | Storage prices are forecasts. A 20-year life is our assumption |
| Every plan has blackouts in a weather year it has never seen, unless it has spare gas plants | Four plans, each tested on the year left out | Only four years |
| Allowing for gas plant failures, spares worth about 15% of peak demand cover every year but the 2021 freeze. If half of Texas gas fails in the freeze, 80% would be needed | The same plans, with 5% out all year, 20% out all winter, or half of Texas out for six days (`results/gas-failures.txt`) | Failures follow the calendar, not the temperature. The operator sees them coming 5 days ahead. Wind and solar failures and fuel shortages are not separate |
| Going from 90% to 100% clean multiplies the cost by 2.5 to 4 | Seven grids, 17 weather years, checked against an exact optimizer | Build costs are official estimates. Recent projects cost more |
| A data center that uses 25% less for an average of 88 hours a year costs 4 to 7% less to power. If it could drop to zero: 17 to 26% | Seven grids at 99% clean, solved with and without it, at three cut depths | How deep and how long can real sites cut in a multi-day winter shortage? The best public test we found was 25% for three hours. Here a typical stretch is 3 to 4 hours, but the longest are 18 to 42 (`results/data-center-stretches.txt`). On-site batteries and generators are not priced |

## Modelling choices worth arguing with

- Greenfield: only today's reactors, dams and lines between regions exist at the start.
- In the line tests, each region must reach 99% clean by itself. In the forecast and surprise-year tests, 99% is measured nationally.
- Three-hour steps. One hourly test changed the answer by 1%.
- 6% cost of capital, solar and wind for 25 years, batteries for 15.
- Existing limits between regions come from the 2024 NERC transfer study. Reactors and dams run as steady output.
- Line cost is MISO's 2023 estimate plus 30% distance for routing.

## What the PyPSA check does and doesn't show

It shares the input numbers with our model and nothing else, and it agrees within 0.04% on every 4-hour battery case tried. With 100-hour batteries the five cases tried differ by up to 0.6%, and ours is always the lower. The likely reason is that our batteries start the year full for free, while PyPSA makes them end the year as full as they began. The line saving matches in both years we could compare. That rules out most coding mistakes in the line model. The forecast and surprise-year tests have not been rebuilt this way. It can't show that the inputs are right, that the simplifications are fair, or that we asked the right question. That is what a human reviewer is for.

Open an issue with anything you find. Corrections will be credited and logged.
