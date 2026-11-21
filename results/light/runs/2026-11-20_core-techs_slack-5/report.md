# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-20_core-techs_slack-5`, 2026-11-20T17:56:10: REM-30seg, solver highs, main slack 5%, repo 8bb6f57, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $13.64 bn/yr, CO2 15.8 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      78.1             80.6
CCGT              47.0                 42.3                        0.0        4.7      28.7             33.4
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4       3.8             53.2
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5       1.0              7.5
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.0              0.9
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  solar  OCGT  total
bus                                           
Panhandle      6.21   0.00   0.00  0.00   6.21
West           5.18   0.00   0.00  0.00   5.18
West Central   0.00   0.00   0.00  1.02   1.02
Far West       0.00   0.00   0.00  0.00   0.00
North (DFW)    8.55  20.22   0.00  0.00  28.77
Central       14.90   0.00   0.00  0.00  14.90
South         37.21   0.00   0.00  0.00  37.21
Houston        6.05   8.45   3.82  0.00  18.32
```


## 2. Technology and transmission ranges within 5% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min    max
CCGT                   0.0   53.1
EGS                    0.0    3.6
OCGT                   0.0   35.7
SMR                    0.0    6.5
nuclear                0.0    4.7
onwind                48.0  120.6
solar                  0.0   35.0
battery                0.0   18.7
transmission (TW-km)   0.0    8.5
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       2.311  2.311
0.01       2.058  2.410
0.10       1.712  2.669
0.25       1.439  3.015
0.50       1.020  3.496
1.00       0.399  4.305
3.00       0.000  6.500
5.00       0.000  8.510
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  solar  OCGT  transmission (TW-km)
least cost        78.09  28.66   3.82  1.02                  2.31
min transmission  69.89  40.11  12.62  5.06                  0.00
max transmission  96.52  17.21   0.00  0.90                  8.51
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min     max
slack (%)             
0.00       0.0   0.000
0.01       0.0   0.037
0.10       0.0   0.374
0.25       0.0   0.936
0.50       0.0   1.871
1.00       0.0   3.742
3.00       0.0  11.227
5.00       0.0  18.708
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  OCGT  transmission (TW-km)
least cost   78.09  28.66     0.00   3.82  1.02                  2.31
min battery  81.64  29.14     0.00   5.11  7.85                  1.79
max battery  77.30  28.82    18.71   3.89  1.02                  2.34
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.007
0.10       0.0  0.074
0.25       0.0  0.184
0.50       0.0  0.368
1.00       0.0  0.732
3.00       0.0  2.177
5.00       0.0  3.597
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  solar  geothermal   OCGT  transmission (TW-km)
least cost  78.09  28.66   3.82         0.0   1.02                  2.31
min EGS     73.65  17.72   5.84         0.0  23.82                  1.31
max EGS     74.49  27.79   1.94         3.6   1.02                  1.79
```


## 4. Which corridors are always worth expanding? (at 5% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  44.69        0.00
Central – South             0.0  37.79        4.77
Panhandle – West            0.0  34.84        1.41
West Central – Far West     0.0  26.87        0.00
South – Houston             0.0  20.72        4.53
West – West Central         0.0  18.25        0.00
Central – Houston           0.0  17.60        0.00
North (DFW) – Central       0.0  10.11        0.00
West Central – South        0.0   8.88        0.00
Panhandle – North (DFW)     0.0   8.00        0.00
West – North (DFW)          0.0   7.07        0.00
West Central – Central      0.0   6.43        0.00
West Central – North (DFW)  0.0   5.15        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 5% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min    max
EGS (GW)                    0.00  0.0   3.60
battery (GW)                0.00  0.0  18.71
transmission (TW-km)        2.31  0.0   8.51
```
