# ERCOT system planning: full mode (REM-3h)

Run `2026-11-12_p48-gas-fix`, 2026-11-12T13:14:26: REM-3h, solver gurobi, main slack 1%, repo 7617b09, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $13.99 bn/yr, CO2 93.0 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      38.2             40.7
CCGT              47.0                  0.0                        0.3       46.7      10.4             57.1
battery           25.6                  0.0                        0.0       25.6       0.0             25.6
solar             49.8                  0.4                        0.0       49.4       1.3             50.7
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        1.2       17.8       0.0             17.8
coal              13.8                  2.7                       11.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   4.8  19.9
CCGT-95CCS             0.0   1.0
EGS                    0.0   0.3
OCGT                   0.0   2.2
SMR                    0.0   0.5
coal                   0.0   0.7
hydrogen_ct            0.0   1.9
nuclear                0.0   0.4
offwind_floating       0.0   0.5
onwind                25.0  49.9
solar                  0.0  14.1
battery                0.0   2.4
transmission (TW-km)   0.0   5.6
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       1.400  1.400
0.01       1.292  1.520
0.10       0.884  2.190
0.25       0.443  3.054
0.50       0.092  4.092
1.00       0.000  5.623
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  transmission (TW-km)
least cost        38.19  10.36     0.00   1.27                  1.40
min transmission  38.69   8.98     0.07   4.81                  0.00
max transmission  31.61  18.30     0.00   0.00                  5.62
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.026
0.10       0.0  0.249
0.25       0.0  0.613
0.50       0.0  1.214
1.00       0.0  2.404
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  geothermal  other  transmission (TW-km)
least cost   38.19  10.36      0.0   1.27        0.00   0.00                  1.40
min battery  38.68  10.28      0.0   2.00        0.08   0.05                  1.37
max battery  37.84  10.34      2.4   1.62        0.00   0.00                  1.35
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.003
0.10       0.0  0.034
0.25       0.0  0.086
0.50       0.0  0.172
1.00       0.0  0.344
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  geothermal  other  transmission (TW-km)
least cost  38.19  10.36      0.0   1.27        0.00   0.00                  1.40
min EGS     38.77  10.22      0.3   1.99        0.00   0.06                  1.37
max EGS     38.09  10.36      0.0   1.24        0.34   0.00                  1.40
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  18.06        0.00
Panhandle – West            0.0  13.73        1.63
Central – Houston           0.0  11.68        4.54
West Central – Far West     0.0  11.16        0.00
Central – South             0.0   9.93        0.00
South – Houston             0.0   9.43        0.00
West – North (DFW)          0.0   7.84        0.00
West – West Central         0.0   7.44        0.00
West Central – South        0.0   4.91        0.00
Panhandle – North (DFW)     0.0   4.78        0.00
West Central – Central      0.0   4.55        0.00
North (DFW) – Central       0.0   3.93        0.00
West Central – North (DFW)  0.0   3.15        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                     0.0  0.0  0.34
battery (GW)                 0.0  0.0  2.40
transmission (TW-km)         1.4  0.0  5.62
```
