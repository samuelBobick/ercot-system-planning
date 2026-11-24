# ERCOT system planning: full mode (REM-3h)

Run `2026-11-24_8zone_tx-1.0_slack-5`, 2026-11-24T14:09:36: REM-3h, solver gurobi, main slack 5%, repo 8d42d4b-dirty, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

## New-build costs (PyPSA-USA / NREL ATB)

`tables/00_costs.csv`

```
                      capital cost ($/MW-yr)  marginal cost ($/MWh)
carrier                                                            
10hr_battery_storage                127493.7                    0.0
2hr_battery_storage                  38549.3                    0.0
4hr_battery_storage                  60785.5                    0.0
6hr_battery_storage                  83021.3                    0.0
8hr_battery_storage                 105257.5                    0.0
CCGT                                 99686.7                   25.4
EGS                                 372501.2                    0.0
OCGT                                 92601.1                   47.7
SMR                                 259093.0                    9.7
nuclear                             290673.9                   10.8
onwind                               85690.2                    0.0
solar                                47905.8                    0.0
```


## 1. Least-cost 2050 system

![01_least_cost_grid](figures/01_least_cost_grid.png)

![01_least_cost_capacity](figures/01_least_cost_capacity.png)

Total cost $16.89 bn/yr, CO2 38.4 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      64.6             67.1
CCGT              47.0                 42.3                        0.0        4.7      35.6             40.3
battery           25.6                 25.6                        0.0        0.0      15.5             15.5
solar             49.8                  0.4                        0.0       49.4      20.6             70.0
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0       -0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5      14.0             20.5
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.0              0.9
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  battery  solar  OCGT  total
bus                                                    
Panhandle      4.98   0.30     0.00   0.00  0.00   5.28
West           0.00   0.00     0.00   0.00  3.46   3.46
West Central   0.00   0.00     0.00   0.39  2.86   3.25
Far West       2.17   0.00     0.00   0.00  0.00   2.17
North (DFW)    6.95  21.19     3.53   0.00  0.00  31.67
Central       20.39   0.00     2.41   0.25  7.68  30.73
South         24.36   2.07     1.33   0.00  0.00  27.76
Houston        5.69  12.00     8.27  19.99  0.00  45.95
```


## 2. Technology and transmission ranges within 5% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min    max
CCGT                   2.7   69.2
EGS                    0.0    5.5
OCGT                   0.0   46.2
SMR                    0.0   11.7
nuclear                0.0    7.9
onwind                36.8  100.3
solar                  0.0   64.7
battery                0.0   59.5
transmission (TW-km)   0.0   10.3
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min     max
slack (%)               
0.00       0.105   0.105
0.01       0.000   0.258
0.10       0.000   0.787
0.25       0.000   1.338
0.50       0.000   1.919
1.00       0.000   2.864
3.00       0.000   6.592
5.00       0.000  10.321
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost        64.55  35.56    15.53  20.62     0.00        0.00  14.00   0.00                  0.10
min transmission  67.76  33.83    18.73  23.56     0.48        0.84  12.54   0.26                  0.00
max transmission  64.88  33.65    15.41  21.11     0.00        0.00  14.35   0.00                 10.32
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       15.531  15.531
0.01       14.416  16.554
0.10       12.941  18.498
0.25       11.417  20.363
0.50        9.715  23.240
1.00        6.962  28.466
3.00        0.464  46.392
5.00        0.000  59.450
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost   64.55  35.56    15.53  20.62      0.0        0.00  14.00   0.00                  0.10
min battery  70.87  39.29     0.00   9.66      0.2        0.37  22.52   0.12                  0.76
max battery  61.31  32.71    59.45  29.33      0.0        0.00  12.46   0.00                  0.07
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.012
0.10       0.0  0.118
0.25       0.0  0.293
0.50       0.0  0.586
1.00       0.0  1.166
3.00       0.0  3.384
5.00       0.0  5.459
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost  64.55  35.56    15.53  20.62     0.00        0.00  14.00   0.00                  0.10
min EGS     68.60  33.24    19.27  24.58     0.58        0.00  12.92   0.33                  0.43
max EGS     59.66  32.36    15.20  16.13     0.00        5.46  14.85   0.00                  0.13
```


## 4. Which corridors are always worth expanding? (at 5% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  82.91        0.00
Panhandle – West            0.0  55.64        0.00
Central – South             0.0  49.88        0.79
West Central – Far West     0.0  49.84        0.00
West – West Central         0.0  33.85        0.00
Central – Houston           0.0  26.93        0.00
South – Houston             0.0  24.01        0.00
North (DFW) – Central       0.0  17.95        0.00
West Central – South        0.0  14.30        0.00
West – North (DFW)          0.0  13.14        0.00
Panhandle – North (DFW)     0.0  12.73        0.00
West Central – Central      0.0  11.64        0.00
West Central – North (DFW)  0.0   9.56        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 5% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min    max
EGS (GW)                    0.00  0.0   5.46
battery (GW)               15.53  0.0  59.45
transmission (TW-km)        0.10  0.0  10.32
```
