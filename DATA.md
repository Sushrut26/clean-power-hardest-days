# Where the data comes from

| Input | Source | Terms | In this folder? |
| --- | --- | --- | --- |
| Hourly US wind, solar and demand, 2007 to 2023 | [Charlie Phillips 2026](https://github.com/charliephillips4201/wxdata-notebooks), built from US national lab weather data. Wind yields rescaled to match each real fleet | CC BY 4.0 | Yes, adapted |
| Measured wind and solar | EIA-930, collected by [PNNL](https://github.com/GODEEEP/renewable-power-evaluation) | BSD 2-Clause repository | Adapted, for western regions |
| Demand on today's grids | [Cleaned EIA-930 records](https://github.com/truggles/EIA_Cleaned_Hourly_Electricity_Demand_Data) | CC BY 4.0 | No |
| Reactors and dams | EIA-860, 2024 | US government data | Adapted |
| Build costs | [EIA Annual Energy Outlook 2026](https://www.eia.gov/Outlooks/Aeo/assumptions/pdf/EMM_Assumptions.pdf) | US government data | As numbers in the code |
| Hourly weather for 40 countries | [Tong et al. 2021](https://github.com/Dantong2021/Geophysical_constraints) | The paper is CC BY 4.0. The data repository has no license file | Not in this folder. The interactive page uses it |
| Offshore wind | Columbia University, [SECTR-NY](https://github.com/SEL-Columbia/sectr-ny) and [wind-reliability](https://github.com/SEL-Columbia/wind-reliability) | No license stated | No. Only our own cost results use it |
| Gas plant failure rates by temperature | Murphy, Sowell and Apt 2019 (doi 10.1016/j.apenergy.2019.113513), read from the national lab model [ReEDS](https://github.com/ReEDS-Model/ReEDS) | BSD 3-Clause (ReEDS) | No, used to choose the scenarios |
| Storage cost cases | [Levin et al. 2026](https://doi.org/10.1016/j.isci.2026.116019), iScience 29, 116019 | As published | As numbers in the code |
