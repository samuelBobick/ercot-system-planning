# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-12_p48-gas-fix`, 2026-11-12T11:47:06: REM-30seg, solver highs, main slack 1%, repo 7617b09, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

## New-build costs (PyPSA-USA / NREL ATB)

`tables/00_costs.csv`

```
                      capital cost ($/MW-yr)  marginal cost ($/MWh)
carrier                                                            
10hr_battery_storage                208626.7                    0.0
2hr_battery_storage                  71921.0                    0.0
4hr_battery_storage                 106097.4                    0.0
6hr_battery_storage                 140273.8                    0.0
8hr_battery_storage                 174450.3                    0.0
CCGT                                104959.4                   21.0
CCGT-95CCS                          176873.6                   29.4
EGS                                 493077.6                    0.0
OCGT                                 92601.1                   36.2
SMR                                 422408.5                   10.1
coal                                279393.5                   22.8
hydrogen_ct                          95961.6                  201.3
nuclear                             465381.5                   11.5
offwind_floating                    378842.1                    0.0
onwind                              101734.3                    0.0
solar                                57101.1                    0.0
```


## 1. Least-cost 2050 system

![01_least_cost_grid](figures/01_least_cost_grid.png)

![01_least_cost_capacity](figures/01_least_cost_capacity.png)

Total cost $12.41 bn/yr, CO2 53.7 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      40.9             43.4
CCGT              47.0                  0.0                        0.3       46.7       5.5             52.2
battery           25.6                  0.0                        0.0       25.6       0.0             25.6
solar             49.8                  0.4                        0.0       49.4       6.1             55.5
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        3.4       15.6       0.0             15.6
coal              13.8                  2.7                       11.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   0.0  12.2
CCGT-95CCS             0.0   0.9
EGS                    0.0   0.3
OCGT                   0.0   2.4
SMR                    0.0   0.4
coal                   0.0   0.6
hydrogen_ct            0.0   1.3
nuclear                0.0   0.3
offwind_floating       0.0   0.4
onwind                27.9  54.9
solar                  0.0  18.9
battery                0.0   1.8
transmission (TW-km)   0.0   3.2
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       1.225  1.225
0.01       0.952  1.325
0.10       0.569  1.520
0.25       0.170  1.810
0.50       0.000  2.262
1.00       0.000  3.162
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind  CCGT  solar  transmission (TW-km)
least cost        40.88  5.51   6.12                  1.23
min transmission  49.04  0.00  12.07                  0.00
max transmission  41.29  5.62   3.91                  3.16
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.018
0.10       0.0  0.175
0.25       0.0  0.438
0.50       0.0  0.876
1.00       0.0  1.751
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind  CCGT  battery  solar  transmission (TW-km)
least cost   40.88  5.51     0.00   6.12                  1.23
min battery  49.22  0.00     0.00   8.49                  0.83
max battery  40.90  5.51     1.75   6.05                  1.24
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.003
0.10       0.0  0.030
0.25       0.0  0.074
0.50       0.0  0.149
1.00       0.0  0.297
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind  CCGT  solar  geothermal  transmission (TW-km)
least cost  40.88  5.51   6.12         0.0                  1.23
min EGS     48.81  0.00   8.26         0.0                  1.00
max EGS     40.81  5.51   6.12         0.3                  1.22
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  16.04        0.00
Central – Houston           0.0  10.90        4.94
Panhandle – West            0.0  10.76        0.00
West Central – Far West     0.0   9.76        0.00
Central – South             0.0   8.80        0.00
South – Houston             0.0   7.91        0.00
West – West Central         0.0   6.54        0.00
North (DFW) – Central       0.0   3.63        0.00
West Central – South        0.0   2.94        0.00
West – North (DFW)          0.0   2.62        0.00
West Central – Central      0.0   2.57        0.00
Panhandle – North (DFW)     0.0   2.44        0.00
West Central – North (DFW)  0.0   1.86        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                    0.00  0.0  0.30
battery (GW)                0.00  0.0  1.75
transmission (TW-km)        1.23  0.0  3.16
```
