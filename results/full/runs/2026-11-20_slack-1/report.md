# ERCOT system planning: full mode (REM-3h)

Run `2026-11-20_slack-1`, 2026-11-20T09:08:13: REM-3h, solver gurobi, main slack 1%, repo 51a4a02, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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
CCGT-95CCS                          146197.8                   27.5
EGS                                 372501.2                    0.0
OCGT                                 92601.1                   47.7
SMR                                 259093.0                    9.7
coal                                286216.7                   29.1
hydrogen_ct                          95961.6                  201.3
nuclear                             290673.9                   10.8
offwind_floating                    262535.4                    0.0
onwind                               85690.2                    0.0
solar                                47905.8                    0.0
```


## 1. Least-cost 2050 system

![01_least_cost_grid](figures/01_least_cost_grid.png)

![01_least_cost_capacity](figures/01_least_cost_capacity.png)

Total cost $17.17 bn/yr, CO2 38.5 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      64.6             67.1
CCGT              47.0                 42.3                        0.0        4.7      34.2             39.0
battery           25.6                 25.6                        0.0        0.0      15.8             15.8
solar             49.8                  0.4                        0.0       49.4      20.8             70.2
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0       -0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5       7.6             14.1
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       7.2              8.1
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  battery  solar  OCGT  other  total
bus                                                           
Panhandle      5.00   0.17     0.00   0.00  0.00   0.00   5.17
West           0.00   0.00     0.00   0.00  1.79   0.00   1.79
West Central   0.00   0.00     0.00   0.00  2.27   0.00   2.27
Far West       2.08   0.00     0.00   0.00  0.00   0.00   2.08
North (DFW)    6.62  23.15     4.01   0.00  0.00   0.00  33.79
Central       21.58   0.00     1.94   1.00  3.49   0.00  28.01
South         23.62   0.68     1.62   0.00  0.00   3.76  29.68
Houston        5.69  10.22     8.20  19.81  0.00   3.43  47.35
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  18.6  53.9
CCGT-95CCS             0.0   4.7
EGS                    0.0   1.2
OCGT                   0.0  28.0
SMR                    0.0   2.9
coal                   0.0   0.9
hydrogen_ct            0.0  16.8
nuclear                0.0   1.8
offwind_floating       0.0   1.0
onwind                52.4  78.4
solar                  5.4  38.5
battery                6.9  28.6
transmission (TW-km)   0.0   1.5
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.022
0.10       0.0  0.200
0.25       0.0  0.468
0.50       0.0  0.858
1.00       0.0  1.548
3.00       0.0  4.080
5.00       0.0  6.609
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  nuclear  geothermal  OCGT  other  transmission (TW-km)
least cost        64.60  34.23    15.77  20.81     0.00        0.00  7.55   7.19                  0.00
min transmission  65.11  33.64    16.71  21.47     0.08        0.13  7.22   7.31                  0.00
max transmission  64.82  33.35    15.55  20.18     0.00        0.00  7.70   7.31                  1.55
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       15.772  15.772
0.01       14.759  16.870
0.10       13.204  18.479
0.25       11.533  20.427
0.50        9.673  23.314
1.00        6.887  28.642
3.00        0.284  46.810
5.00        0.000  59.937
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar   OCGT  other  transmission (TW-km)
least cost   64.60  34.23    15.77  20.81   7.55   7.19                   0.0
min battery  68.54  37.50     6.89   9.70  10.13   8.25                   0.0
max battery  65.26  33.18    28.64  23.43   8.41   5.98                   0.0
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.012
0.10       0.0  0.120
0.25       0.0  0.299
0.50       0.0  0.596
1.00       0.0  1.187
3.00       0.0  3.438
5.00       0.0  5.546
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal  OCGT  other  transmission (TW-km)
least cost  64.60  34.23    15.77  20.81      0.0        0.00  7.55   7.19                  0.00
min EGS     65.42  33.65    16.58  21.54      0.1        0.00  6.85   7.65                  0.02
max EGS     63.36  33.73    15.57  19.72      0.0        1.19  7.36   7.47                  0.00
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  11.25         0.0
Central – South             0.0   9.35         0.0
Panhandle – West            0.0   7.69         0.0
West Central – Far West     0.0   6.77         0.0
Central – Houston           0.0   4.93         0.0
South – Houston             0.0   4.60         0.0
West – West Central         0.0   4.59         0.0
North (DFW) – Central       0.0   2.48         0.0
West Central – South        0.0   2.06         0.0
West – North (DFW)          0.0   1.78         0.0
Panhandle – North (DFW)     0.0   1.75         0.0
West Central – Central      0.0   1.59         0.0
West Central – North (DFW)  0.0   1.30         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min    max
EGS (GW)                    0.00  0.00   1.19
battery (GW)               15.77  6.89  28.64
transmission (TW-km)        0.00  0.00   1.55
```
