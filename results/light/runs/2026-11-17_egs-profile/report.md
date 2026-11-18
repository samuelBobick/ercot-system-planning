# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-17_egs-profile`, 2026-11-17T15:47:43: REM-30seg, solver highs, main slack 1%, repo 0c0df09, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $11.28 bn/yr, CO2 35.9 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      47.7             50.2
CCGT              47.0                  0.0                        0.0       47.0       0.0             47.0
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4      13.1             62.5
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        4.0       15.0       0.0             15.0
coal              13.8                  2.7                       11.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind  solar  total
bus                              
Panhandle      4.74    0.0   4.74
West           2.58    0.0   2.58
West Central   0.00    0.0   0.00
Far West       0.00    0.0   0.00
North (DFW)    7.98    0.0   7.98
Central       13.37    0.0  13.37
South         16.35    0.0  16.35
Houston        2.68   13.1  15.77
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   0.0   1.7
CCGT-95CCS             0.0   0.8
EGS                    0.0   0.6
OCGT                   0.0   1.7
SMR                    0.0   0.4
coal                   0.0   0.5
hydrogen_ct            0.0   1.2
nuclear                0.0   0.3
offwind_floating       0.0   0.4
onwind                40.0  54.8
solar                  2.4  20.4
battery                0.0   2.0
transmission (TW-km)   0.0   1.5
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.043
0.10       0.0  0.321
0.25       0.0  0.600
0.50       0.0  0.969
1.00       0.0  1.485
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind  solar  transmission (TW-km)
least cost        47.69  13.10                  0.00
min transmission  53.96  12.02                  0.00
max transmission  51.33   5.82                  1.48
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.020
0.10       0.0  0.203
0.25       0.0  0.508
0.50       0.0  1.015
1.00       0.0  2.031
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind  battery  solar  transmission (TW-km)
least cost   47.69     0.00  13.10                  0.00
min battery  50.72     0.00  12.06                  0.06
max battery  47.69     2.03  13.10                  0.00
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.006
0.10       0.0  0.061
0.25       0.0  0.152
0.50       0.0  0.304
1.00       0.0  0.608
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind  solar  geothermal  transmission (TW-km)
least cost  47.69  13.10        0.00                  0.00
min EGS     51.05  11.74        0.00                  0.09
max EGS     47.70  12.23        0.61                  0.00
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min   max  least cost
West – Far West             0.0  7.39         0.0
Central – Houston           0.0  5.80         0.0
Panhandle – West            0.0  4.96         0.0
West Central – Far West     0.0  4.44         0.0
Central – South             0.0  4.07         0.0
South – Houston             0.0  3.86         0.0
West – West Central         0.0  3.02         0.0
North (DFW) – Central       0.0  1.60         0.0
West – North (DFW)          0.0  1.17         0.0
Panhandle – North (DFW)     0.0  1.14         0.0
West Central – South        0.0  1.12         0.0
West Central – Central      0.0  1.02         0.0
West Central – North (DFW)  0.0  0.85         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                     0.0  0.0  0.61
battery (GW)                 0.0  0.0  2.03
transmission (TW-km)         0.0  0.0  1.48
```
