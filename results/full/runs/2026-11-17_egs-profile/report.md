# ERCOT system planning: full mode (REM-3h)

Run `2026-11-17_egs-profile`, 2026-11-17T18:05:59: REM-3h, solver gurobi, main slack 1%, repo 0c0df09, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $14.05 bn/yr, CO2 96.7 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      58.1             60.6
CCGT              47.0                  0.0                        0.0       47.0       0.0             47.0
battery           25.6                 25.6                        0.0        0.0       0.3              0.3
solar             49.8                  0.4                        0.0       49.4       0.9             50.3
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        0.0       19.0       0.0             19.0
coal              13.8                  2.7                        2.3        8.7       0.0              8.7
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind  battery  solar  total
bus                                       
Panhandle      3.91     0.00   0.00   3.91
West           0.00     0.00   0.00   0.00
West Central   0.00     0.00   0.00   0.00
Far West       4.31     0.00   0.00   4.31
North (DFW)    2.16     0.33   0.00   2.49
Central       20.74     0.00   0.00  20.74
South         18.96     0.00   0.00  18.96
Houston        7.98     0.00   0.87   8.85
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   0.0   3.8
CCGT-95CCS             0.0   1.4
EGS                    0.0   1.0
OCGT                   0.0   4.1
SMR                    0.0   0.6
coal                   0.0   0.8
hydrogen_ct            0.0   3.5
nuclear                0.0   0.5
offwind_floating       0.0   0.5
onwind                46.8  67.3
solar                  0.0  12.1
battery                0.0  11.3
transmission (TW-km)   0.0   1.9
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       0.032  0.032
0.01       0.000  0.215
0.10       0.000  0.585
0.25       0.000  0.954
0.50       0.000  1.344
1.00       0.000  1.905
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind  CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost        58.07  0.00     0.33   0.87        0.00  0.00   0.00                  0.03
min transmission  58.31  0.06     1.22   2.04        0.11  0.06   0.07                  0.00
max transmission  56.25  0.00     0.00   0.00        0.00  0.00   0.00                  1.91
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
             min     max
slack (%)               
0.00       0.328   0.328
0.01       0.000   1.253
0.10       0.000   3.398
0.25       0.000   5.524
0.50       0.000   8.011
1.00       0.000  11.280
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind  CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost   58.07  0.00     0.33   0.87        0.00  0.00   0.00                  0.03
min battery  58.28  0.07     0.00   1.99        0.13  0.06   0.09                  0.03
max battery  54.86  0.00    11.28   5.63        0.00  0.00   0.00                  0.06
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.010
0.10       0.0  0.104
0.25       0.0  0.261
0.50       0.0  0.520
1.00       0.0  1.034
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind  CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost  58.07  0.00     0.33   0.87        0.00  0.00   0.00                  0.03
min EGS     58.39  0.07     1.47   2.11        0.00  0.07   0.09                  0.05
max EGS     56.85  0.00     0.21   0.46        1.03  0.00   0.00                  0.00
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min   max  least cost
West – Far West             0.0  9.26         0.0
Central – South             0.0  7.66         0.0
Panhandle – West            0.0  6.14         0.0
South – Houston             0.0  5.88         0.1
Central – Houston           0.0  5.76         0.0
West Central – Far West     0.0  5.58         0.0
West – West Central         0.0  3.76         0.0
North (DFW) – Central       0.0  2.04         0.0
West Central – South        0.0  1.72         0.0
West – North (DFW)          0.0  1.46         0.0
Panhandle – North (DFW)     0.0  1.40         0.0
West Central – Central      0.0  1.29         0.0
West Central – North (DFW)  0.0  1.06         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min    max
EGS (GW)                    0.00  0.0   1.03
battery (GW)                0.33  0.0  11.28
transmission (TW-km)        0.03  0.0   1.91
```
