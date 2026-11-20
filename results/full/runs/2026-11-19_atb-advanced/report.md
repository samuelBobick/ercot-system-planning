# ERCOT system planning: full mode (REM-3h)

Run `2026-11-19_atb-advanced`, 2026-11-19T19:45:06: REM-3h, solver gurobi, main slack 1%, repo 901fed7, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $16.31 bn/yr, CO2 39.1 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      64.2             66.8
CCGT              47.0                 42.3                        0.0        4.7      34.7             39.4
battery           25.6                 25.6                        0.0        0.0      14.8             14.8
solar             49.8                  0.4                        0.0       49.4      20.2             69.6
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5       6.1             12.6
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
West           0.00   0.00     0.00   0.00  0.13   0.13
West Central   0.00   0.00     0.00   0.00  2.19   2.19
Far West       2.80   0.00     0.00   0.00  0.00   2.80
North (DFW)    7.11  22.70     3.36   0.00  0.00  33.18
Central       20.05   0.00     2.62   1.32  3.76  27.74
South         23.27   1.23     1.33   0.00  0.00  25.82
Houston        6.04  10.43     7.52  18.89  0.00  42.88
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  20.0  48.2
CCGT-95CCS             0.0   4.5
EGS                    0.0   1.1
OCGT                   0.0  20.1
SMR                    0.0   2.8
coal                   0.0   0.9
hydrogen_ct            0.0   7.8
nuclear                0.0   1.7
offwind_floating       0.0   0.9
onwind                52.0  78.0
solar                  4.8  34.6
battery                6.8  27.6
transmission (TW-km)   0.0   1.4
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.019
0.10       0.0  0.177
0.25       0.0  0.425
0.50       0.0  0.795
1.00       0.0  1.421
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  nuclear  geothermal  OCGT  other  transmission (TW-km)
least cost        64.25  34.66    14.82  20.22     0.00        0.00  6.09    0.0                  0.00
min transmission  65.05  34.25    15.04  20.65     0.06        0.16  5.66    0.3                  0.00
max transmission  64.08  34.32    14.63  19.95     0.00        0.00  5.83    0.0                  1.42
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       14.823  14.823
0.01       13.952  15.425
0.10       12.186  17.551
0.25       10.883  19.542
0.50        9.371  22.500
1.00        6.807  27.569
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  OCGT  transmission (TW-km)
least cost   64.25  34.66    14.82  20.22  6.09                   0.0
min battery  67.80  38.11     6.81   9.83  8.88                   0.0
max battery  65.53  33.51    27.57  20.95  6.12                   0.0
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.011
0.10       0.0  0.114
0.25       0.0  0.284
0.50       0.0  0.567
1.00       0.0  1.130
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal  OCGT  other  transmission (TW-km)
least cost  64.25  34.66    14.82  20.22     0.00        0.00  6.09   0.00                  0.00
min EGS     65.23  34.12    15.07  20.79     0.08        0.00  5.78   0.33                  0.01
max EGS     62.83  34.13    14.44  19.43     0.00        1.13  6.36   0.00                  0.00
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  10.69         0.0
Central – South             0.0   8.23         0.0
Panhandle – West            0.0   7.18         0.0
West Central – Far West     0.0   6.45         0.0
Central – Houston           0.0   4.57         0.0
West – West Central         0.0   4.36         0.0
South – Houston             0.0   4.31         0.0
North (DFW) – Central       0.0   2.35         0.0
West Central – South        0.0   1.93         0.0
West – North (DFW)          0.0   1.69         0.0
Panhandle – North (DFW)     0.0   1.64         0.0
West Central – Central      0.0   1.51         0.0
West Central – North (DFW)  0.0   1.23         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min    max
EGS (GW)                    0.00  0.00   1.13
battery (GW)               14.82  6.81  27.57
transmission (TW-km)        0.00  0.00   1.42
```
