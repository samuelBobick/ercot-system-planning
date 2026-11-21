# ERCOT system planning: full mode (REM-3h)

Run `2026-11-20_core-techs_slack-5`, 2026-11-20T20:02:58: REM-3h, solver gurobi, main slack 5%, repo 8bb6f57, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $17.19 bn/yr, CO2 38.4 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      64.7             67.2
CCGT              47.0                 42.3                        0.0        4.7      35.9             40.6
battery           25.6                 25.6                        0.0        0.0      15.3             15.3
solar             49.8                  0.4                        0.0       49.4      20.2             69.6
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
Panhandle      4.99   0.27     0.00   0.00  0.00   5.26
West           0.00   0.00     0.00   0.00  3.42   3.42
West Central   0.00   0.00     0.00   0.33  2.94   3.27
Far West       2.33   0.00     0.00   0.00  0.00   2.33
North (DFW)    6.97  20.39     3.48   0.00  0.00  30.84
Central       21.20   0.00     2.31   0.02  7.64  31.17
South         23.53   2.66     1.40   0.00  0.00  27.59
Houston        5.69  12.55     8.16  19.85  0.00  46.26
```


## 2. Technology and transmission ranges within 5% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   3.0  69.5
EGS                    0.0   5.5
OCGT                   0.0  46.4
SMR                    0.0  11.8
nuclear                0.0   8.0
onwind                36.6  99.7
solar                  0.0  65.2
battery                0.0  60.0
transmission (TW-km)   0.0   6.7
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.028
0.10       0.0  0.225
0.25       0.0  0.496
0.50       0.0  0.892
1.00       0.0  1.586
3.00       0.0  4.118
5.00       0.0  6.650
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost        64.71  35.87    15.35  20.20     0.00        0.00  14.00   0.00                  0.00
min transmission  67.66  33.59    18.89  24.18     0.47        0.88  12.55   0.27                  0.00
max transmission  64.75  34.13    15.60  20.64     0.00        0.00  14.44   0.00                  6.65
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       15.348  15.348
0.01       14.343  16.483
0.10       12.927  18.313
0.25       11.440  20.264
0.50        9.745  23.100
1.00        6.928  28.388
3.00        0.449  46.768
5.00        0.000  60.009
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost   64.71  35.87    15.35  20.20     0.00        0.00  14.00   0.00                  0.00
min battery  70.71  40.76     0.00  10.14     0.21        0.39  21.57   0.12                  0.02
max battery  61.68  32.93    60.01  29.38     0.00        0.00  12.13   0.00                  0.00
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
0.25       0.0  0.300
0.50       0.0  0.598
1.00       0.0  1.189
3.00       0.0  3.441
5.00       0.0  5.548
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost  64.71  35.87    15.35  20.20     0.00        0.00  14.00   0.00                  0.00
min EGS     69.23  33.42    19.39  24.52     0.62        0.00  12.76   0.34                  0.04
max EGS     59.33  32.69    15.26  16.18     0.00        5.55  14.76   0.00                  0.00
```


## 4. Which corridors are always worth expanding? (at 5% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  56.30         0.0
Panhandle – West            0.0  37.79         0.0
West Central – Far West     0.0  33.84         0.0
Central – South             0.0  33.80         0.0
West – West Central         0.0  22.99         0.0
Central – Houston           0.0  18.25         0.0
South – Houston             0.0  16.13         0.0
North (DFW) – Central       0.0  12.18         0.0
West Central – South        0.0   9.58         0.0
West – North (DFW)          0.0   8.92         0.0
Panhandle – North (DFW)     0.0   8.64         0.0
West Central – Central      0.0   7.87         0.0
West Central – North (DFW)  0.0   6.49         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 5% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min    max
EGS (GW)                    0.00  0.0   5.55
battery (GW)               15.35  0.0  60.01
transmission (TW-km)        0.00  0.0   6.65
```
