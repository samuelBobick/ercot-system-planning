# ERCOT system planning: full mode (REM-3h)

Run `2026-11-16_itc-storage-egs`, 2026-11-17T00:14:34: REM-3h, solver gurobi, main slack 1%, repo e28b7c3, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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
CCGT                                104959.4                   21.0
CCGT-95CCS                          176873.6                   29.4
EGS                                 372501.2                    0.0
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

Total cost $13.04 bn/yr, CO2 94.8 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      37.0             39.5
CCGT              47.0                  0.0                        0.3       46.7      10.4             57.1
battery           25.6                  0.0                        0.0       25.6       0.0             25.6
solar             49.8                  0.4                        0.0       49.4       4.5             53.9
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        2.0       17.0       0.0             17.0
coal              13.8                  2.7                       11.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   4.5  16.5
CCGT-95CCS             0.0   0.9
EGS                    0.0   0.4
OCGT                   0.0   2.1
SMR                    0.0   0.5
coal                   0.0   0.6
hydrogen_ct            0.0   1.8
nuclear                0.0   0.4
offwind_floating       0.0   0.5
onwind                24.4  49.2
solar                  0.0  16.0
battery                0.0   3.2
transmission (TW-km)   0.0   1.9
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       0.255  0.255
0.01       0.226  0.294
0.10       0.075  0.552
0.25       0.000  0.868
0.50       0.000  1.296
1.00       0.000  1.857
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  geothermal  transmission (TW-km)
least cost        37.01  10.43     0.00   4.46        0.00                  0.26
min transmission  38.86   8.97     0.19   4.99        0.07                  0.00
max transmission  37.42  11.16     0.00   1.04        0.00                  1.86
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.032
0.10       0.0  0.320
0.25       0.0  0.799
0.50       0.0  1.590
1.00       0.0  3.153
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  geothermal  transmission (TW-km)
least cost   37.01  10.43     0.00   4.46        0.00                  0.26
min battery  37.44  10.36     0.00   5.16        0.11                  0.26
max battery  36.67  10.57     3.15   4.48        0.00                  0.26
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.004
0.10       0.0  0.044
0.25       0.0  0.110
0.50       0.0  0.221
1.00       0.0  0.441
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  geothermal  other  transmission (TW-km)
least cost  37.01  10.43     0.00   4.46        0.00   0.00                  0.26
min EGS     37.51  10.34     0.37   5.23        0.00   0.05                  0.25
max EGS     36.80  10.44     0.00   4.46        0.44   0.00                  0.26
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min   max  least cost
West – Far West             0.0  8.55        0.00
Panhandle – West            0.0  7.32        1.51
Central – Houston           0.0  6.15        0.00
West Central – Far West     0.0  5.33        0.00
Central – South             0.0  4.70        0.00
South – Houston             0.0  4.16        0.00
West – West Central         0.0  3.55        0.00
West – North (DFW)          0.0  2.14        0.00
North (DFW) – Central       0.0  1.85        0.00
West Central – South        0.0  1.54        0.00
Panhandle – North (DFW)     0.0  1.46        0.00
West Central – Central      0.0  1.37        0.00
West Central – North (DFW)  0.0  1.10        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                    0.00  0.0  0.44
battery (GW)                0.00  0.0  3.15
transmission (TW-km)        0.26  0.0  1.86
```
