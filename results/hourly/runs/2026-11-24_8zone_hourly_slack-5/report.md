# ERCOT system planning: hourly mode (REM)

Run `2026-11-24_8zone_hourly_slack-5`, 2026-11-25T11:59:57: REM, solver gurobi, main slack 5%, repo c6024fe-dirty, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $17.04 bn/yr, CO2 40.4 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      63.0             65.5
CCGT              47.0                 42.3                        0.0        4.7      36.1             40.8
battery           25.6                 25.6                        0.0        0.0      20.0             20.0
solar             49.8                  0.4                        0.0       49.4      19.5             68.9
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5      13.6             20.2
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.0              0.9
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  battery  solar  OCGT  total
bus                                                    
Panhandle      4.17   0.89     0.00   0.00  0.00   5.06
West           0.00   0.00     0.00   0.00  2.94   2.94
West Central   0.00   0.00     0.00   0.83  2.64   3.47
Far West       1.74   0.00     0.00   0.00  0.00   1.74
North (DFW)    5.56  21.54     6.73   0.00  0.00  33.83
Central       19.93   0.00     2.79   0.56  8.06  31.35
South         25.51   1.46     3.34   0.00  0.00  30.30
Houston        6.10  12.21     7.11  18.12  0.00  43.53
```


## 2. Technology and transmission ranges within 5% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   3.9  69.7
EGS                    0.0   5.6
OCGT                   0.0  46.1
SMR                    0.0  11.9
nuclear                0.0   8.1
onwind                37.7  97.8
solar                  0.0  61.6
battery                0.0  62.0
transmission (TW-km)   0.0  10.6
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min     max
slack (%)               
0.00       0.266   0.266
0.01       0.103   0.414
0.10       0.000   0.965
0.25       0.000   1.513
0.50       0.000   2.084
1.00       0.000   3.033
3.00       0.000   6.795
5.00       0.000  10.557
```

![03_transmission_grid](figures/03_transmission_grid.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost        63.00  36.10    19.97  19.52     0.00        0.00  13.64   0.00                  0.27
min transmission  66.87  34.73    21.31  21.95     0.51        0.89  11.99   0.29                  0.00
max transmission  64.97  35.42    19.18  16.93     0.00        0.00  13.44   0.00                 10.56
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       19.973  19.973
0.01       18.947  20.702
0.10       17.254  22.130
0.25       16.034  23.724
0.50       14.329  26.349
1.00       11.452  31.578
3.00        4.190  49.126
5.00        0.000  61.975
```

![03_battery_grid](figures/03_battery_grid.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar   OCGT  transmission (TW-km)
least cost   63.00  36.10    19.97  19.52  13.64                  0.27
min battery  67.21  44.07     0.00   1.92  23.87                  1.22
max battery  63.39  32.95    61.98  25.16  12.85                  0.08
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
1.00       0.0  1.186
3.00       0.0  3.456
5.00       0.0  5.553
```

![03_EGS_grid](figures/03_EGS_grid.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost  63.00  36.10    19.97  19.52     0.00        0.00  13.64   0.00                  0.27
min EGS     68.31  34.15    21.50  23.80     0.61        0.00  12.27   0.33                  0.41
max EGS     58.51  32.17    19.60  15.92     0.00        5.55  14.49   0.00                  0.28
```


## 3. New capacity in each case (at 5% slack)

![03_builds](figures/03_builds.png)


## 4. Which corridors are always worth expanding? (at 5% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  83.66        0.00
Panhandle – West            0.0  55.83        0.00
Central – South             0.0  51.11        2.02
West Central – Far West     0.0  50.28        0.00
West – West Central         0.0  34.16        0.00
Central – Houston           0.0  26.97        0.00
South – Houston             0.0  24.74        0.00
North (DFW) – Central       0.0  18.13        0.00
West Central – South        0.0  14.50        0.00
West – North (DFW)          0.0  13.25        0.00
Panhandle – North (DFW)     0.0  12.74        0.00
West Central – Central      0.0  11.77        0.00
West Central – North (DFW)  0.0   9.65        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 5% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min    max
EGS (GW)                    0.00  0.0   5.55
battery (GW)               19.97  0.0  61.98
transmission (TW-km)        0.27  0.0  10.56
```
