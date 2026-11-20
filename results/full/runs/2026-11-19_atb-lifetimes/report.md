# ERCOT system planning: full mode (REM-3h)

Run `2026-11-19_atb-lifetimes`, 2026-11-19T12:22:52: REM-3h, solver gurobi, main slack 1%, repo 02190a4, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

## New-build costs (PyPSA-USA / NREL ATB)

`tables/00_costs.csv`

```
                      capital cost ($/MW-yr)  marginal cost ($/MWh)
carrier                                                            
10hr_battery_storage                164735.6                    0.0
2hr_battery_storage                  56449.7                    0.0
4hr_battery_storage                  83521.0                    0.0
6hr_battery_storage                 110592.5                    0.0
8hr_battery_storage                 137664.0                    0.0
CCGT                                104959.4                   25.5
CCGT-95CCS                          176873.6                   29.4
EGS                                 372501.2                    0.0
OCGT                                 92601.1                   47.7
SMR                                 422408.5                   10.1
coal                                279393.5                   29.3
hydrogen_ct                          95961.6                  201.3
nuclear                             465381.5                   11.5
offwind_floating                    378842.1                    0.0
onwind                              101734.3                    0.0
solar                                57101.1                    0.0
```


## 1. Least-cost 2050 system

![01_least_cost_grid](figures/01_least_cost_grid.png)

![01_least_cost_capacity](figures/01_least_cost_capacity.png)

Total cost $18.14 bn/yr, CO2 50.6 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      58.9             61.4
CCGT              47.0                 42.3                        0.0        4.7      35.7             40.4
battery           25.6                 25.6                        0.0        0.0      10.4             10.4
solar             49.8                  0.4                        0.0       49.4       9.2             58.6
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5      11.7             18.2
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.0              0.9
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  battery  solar  OCGT  total
bus                                                    
Panhandle      5.03   0.00     0.00    0.0  0.00   5.03
West           0.00   0.00     0.00    0.0  2.04   2.04
West Central   0.00   0.00     0.00    0.0  2.85   2.85
Far West       0.79   0.00     0.00    0.0  0.00   0.79
North (DFW)    5.10  22.28     3.27    0.0  0.00  30.66
Central       19.87   0.00     2.16    0.0  6.77  28.80
South         21.85   0.87     1.90    0.0  0.00  24.62
Houston        6.22  12.54     3.07    9.2  0.00  31.04
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  21.3  53.5
CCGT-95CCS             0.0   2.9
EGS                    0.0   1.5
OCGT                   0.0  25.7
SMR                    0.0   0.9
coal                   0.0   1.1
hydrogen_ct            0.0  10.1
nuclear                0.0   0.7
offwind_floating       0.0   0.6
onwind                47.5  72.0
solar                  0.0  25.0
battery                1.3  19.9
transmission (TW-km)   0.0   1.7
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.025
0.10       0.0  0.239
0.25       0.0  0.526
0.50       0.0  0.939
1.00       0.0  1.691
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  geothermal   OCGT  other  transmission (TW-km)
least cost        58.87  35.69    10.40   9.20        0.00  11.65   0.00                  0.00
min transmission  59.78  35.28    10.81  10.12        0.18  11.05   0.28                  0.00
max transmission  59.67  35.81     9.38   6.74        0.00  11.76   0.00                  1.69
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       10.402  10.402
0.01        9.498  11.103
0.10        7.421  12.653
0.25        5.577  14.275
0.50        4.036  16.197
1.00        1.333  19.922
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar   OCGT  other  transmission (TW-km)
least cost   58.87  35.69    10.40   9.20  11.65   0.00                   0.0
min battery  61.19  38.52     1.33   3.94  16.08   1.15                   0.0
max battery  57.42  35.36    19.92  12.99   9.54   0.00                   0.0
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.016
0.10       0.0  0.157
0.25       0.0  0.392
0.50       0.0  0.783
1.00       0.0  1.548
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost  58.87  35.69    10.40   9.20     0.00        0.00  11.65   0.00                  0.00
min EGS     60.09  35.07    10.89  10.25     0.05        0.00  11.13   0.37                  0.02
max EGS     57.76  35.18     9.85   7.14     0.00        1.55  11.85   0.00                  0.00
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  11.89         0.0
Central – South             0.0   9.49         0.0
Panhandle – West            0.0   8.13         0.0
West Central – Far West     0.0   7.15         0.0
Central – Houston           0.0   5.14         0.0
South – Houston             0.0   4.93         0.0
West – West Central         0.0   4.85         0.0
North (DFW) – Central       0.0   2.65         0.0
West Central – South        0.0   2.20         0.0
West – North (DFW)          0.0   1.88         0.0
Panhandle – North (DFW)     0.0   1.86         0.0
West Central – Central      0.0   1.69         0.0
West Central – North (DFW)  0.0   1.37         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min    max
EGS (GW)                     0.0  0.00   1.55
battery (GW)                10.4  1.33  19.92
transmission (TW-km)         0.0  0.00   1.69
```
