# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-19_prm-10`, 2026-11-19T22:16:27: REM-30seg, solver highs, main slack 1%, repo bc41bfb, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $13.64 bn/yr, CO2 15.9 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      78.1             80.6
CCGT              47.0                 42.3                        0.0        4.7      28.6             33.4
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4       3.8             53.2
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5       0.5              7.0
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.6              1.4
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  solar  OCGT  other  total
bus                                                  
Panhandle      6.25   0.00   0.00  0.00   0.00   6.25
West           5.20   0.00   0.00  0.00   0.00   5.20
West Central   0.00   0.00   0.00  0.46   0.00   0.46
Far West       0.00   0.00   0.00  0.00   0.00   0.00
North (DFW)    8.51  20.20   0.00  0.00   0.00  28.70
Central       14.90   0.00   0.00  0.00   0.00  14.90
South         37.19   0.00   0.00  0.00   0.00  37.19
Houston        6.05   8.45   3.82  0.00   0.56  18.88
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  13.2  40.3
CCGT-95CCS             0.0   3.6
EGS                    0.0   0.7
OCGT                   0.0  13.2
SMR                    0.0   1.4
coal                   0.0   0.7
hydrogen_ct            0.0   9.6
nuclear                0.0   1.0
offwind_floating       0.0   0.7
onwind                62.1  95.5
solar                  0.0  14.4
battery                0.0   3.7
transmission (TW-km)   0.4   4.3
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       2.313  2.313
0.01       2.060  2.424
0.10       1.709  2.684
0.25       1.437  3.044
0.50       1.018  3.516
1.00       0.397  4.320
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  solar  OCGT  other  transmission (TW-km)
least cost        78.09  28.64   3.82  0.46   0.56                  2.31
min transmission  67.80  34.23  11.05  1.34   1.85                  0.40
max transmission  90.07  20.47   0.00  0.00   1.04                  4.32
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.037
0.10       0.0  0.374
0.25       0.0  0.936
0.50       0.0  1.871
1.00       0.0  3.742
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  OCGT  other  transmission (TW-km)
least cost   78.09  28.64     0.00   3.82  0.46   0.56                  2.31
min battery  70.05  31.66     0.00   9.31  0.00   3.98                  1.23
max battery  78.05  28.58     3.74   3.83  0.46   0.56                  2.33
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
1.00       0.0  0.733
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  solar  geothermal  OCGT  other  transmission (TW-km)
least cost  78.09  28.64   3.82        0.00  0.46   0.56                  2.31
min EGS     74.16  26.38   5.56        0.00  0.00   7.02                  1.72
max EGS     76.73  28.95   3.62        0.73  0.46   0.56                  2.13
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                             min    max  least cost
Central – South             0.32  17.23        4.75
Panhandle – West            0.00  11.07        1.44
South – Houston             0.00   9.80        4.53
West – Far West             0.00   8.94        0.00
Central – Houston           0.00   7.26        0.00
West Central – Far West     0.00   5.39        0.00
West – West Central         0.00   3.65        0.00
North (DFW) – Central       0.00   2.22        0.00
West Central – South        0.00   2.06        0.00
Panhandle – North (DFW)     0.00   1.76        0.00
West – North (DFW)          0.00   1.42        0.00
West Central – Central      0.00   1.38        0.00
West Central – North (DFW)  0.00   1.03        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                    0.00  0.0  0.73
battery (GW)                0.00  0.0  3.74
transmission (TW-km)        2.31  0.4  4.32
```
