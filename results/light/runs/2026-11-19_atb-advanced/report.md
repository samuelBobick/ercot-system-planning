# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-19_atb-advanced`, 2026-11-19T18:15:18: REM-30seg, solver highs, main slack 1%, repo ffdef77-dirty, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $12.86 bn/yr, CO2 17.9 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      76.3             78.8
CCGT              47.0                 42.3                        0.0        4.7      21.9             26.6
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4       2.6             52.1
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.4                        0.0        6.5       0.0              6.5
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.0              0.9
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  solar  total
bus                                     
Panhandle      4.85   0.00   0.00   4.85
West           4.21   0.00   0.00   4.21
West Central   0.00   0.00   0.00   0.00
Far West       1.38   0.00   0.00   1.38
North (DFW)    7.72  17.19   0.00  24.91
Central       15.95   0.00   0.00  15.95
South         36.16   0.00   0.00  36.16
Houston        5.99   4.67   2.65  13.31
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  10.8  32.3
CCGT-95CCS             0.0   3.3
EGS                    0.0   0.7
OCGT                   0.0   8.5
SMR                    0.0   1.4
coal                   0.0   0.7
hydrogen_ct            0.0   2.0
nuclear                0.0   0.9
offwind_floating       0.0   0.7
onwind                62.5  93.0
solar                  0.0  12.9
battery                0.0   3.5
transmission (TW-km)   0.5   4.3
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       2.308  2.308
0.01       2.183  2.464
0.10       1.887  2.906
0.25       1.595  3.205
0.50       1.196  3.592
1.00       0.468  4.272
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  solar  transmission (TW-km)
least cost        76.26  21.86   2.65                  2.31
min transmission  67.50  28.51  10.47                  0.47
max transmission  84.53  15.90   0.00                  4.27
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.035
0.10       0.0  0.349
0.25       0.0  0.874
0.50       0.0  1.747
1.00       0.0  3.494
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  transmission (TW-km)
least cost   76.26  21.86     0.00   2.65                  2.31
min battery  90.64  13.11     0.00   0.00                  3.40
max battery  76.21  21.85     3.49   2.65                  2.31
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.007
0.10       0.0  0.069
0.25       0.0  0.173
0.50       0.0  0.345
1.00       0.0  0.688
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  solar  geothermal  transmission (TW-km)
least cost  76.26  21.86   2.65        0.00                  2.31
min EGS     89.70  13.15   0.00        0.00                  3.44
max EGS     76.31  21.26   1.65        0.69                  2.31
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                             min    max  least cost
Central – South             0.29  15.59        4.81
Panhandle – West            0.00  10.71        0.00
South – Houston             0.00   9.78        5.25
West – Far West             0.00   8.42        0.00
Central – Houston           0.00   7.43        0.00
West Central – Far West     0.00   5.10        0.00
West – West Central         0.00   3.44        0.00
North (DFW) – Central       0.00   1.96        0.00
West Central – South        0.00   1.84        0.00
Panhandle – North (DFW)     0.00   1.63        0.00
West – North (DFW)          0.00   1.33        0.00
West Central – Central      0.00   1.23        0.00
West Central – North (DFW)  0.00   0.97        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min   max
EGS (GW)                    0.00  0.00  0.69
battery (GW)                0.00  0.00  3.49
transmission (TW-km)        2.31  0.47  4.27
```
