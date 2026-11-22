# ERCOT system planning: full mode (REM-3h)

Run `2026-11-21_24node_slack-5`, 2026-11-21T17:54:45: REM-3h, solver gurobi, main slack 5%, repo 7060ad2, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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
CCGT                                 99686.7                   26.0
EGS                                 372501.2                    0.0
OCGT                                 92601.1                   47.8
SMR                                 259093.0                    9.7
nuclear                             291933.2                   10.6
onwind                               85690.2                    0.0
solar                                47905.8                    0.0
```


## 1. Least-cost 2050 system

![01_least_cost_grid](figures/01_least_cost_grid.png)

![01_least_cost_capacity](figures/01_least_cost_capacity.png)

Total cost $17.37 bn/yr, CO2 38.2 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      63.0             65.5
CCGT              47.0                 42.7                        0.0        4.3      36.0             40.3
battery           25.6                 25.6                        0.0        0.0      17.1             17.1
solar             49.8                  0.4                        0.0       49.4      22.2             71.6
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 19.2                        0.0        6.7      13.5             20.2
coal              13.8                 13.8                        0.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.9       0.0              0.9
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier          wind   CCGT  battery  solar  OCGT  total
bus                                                      
Panhandle 1      4.25   0.00     0.28   0.00  0.00   4.54
West 1           0.00   0.00     2.10   0.00  0.00   2.10
West Central 1   8.84   0.00     0.55   0.00  4.67  14.06
Far West 1       4.99   0.00     0.53   0.00  0.00   5.52
North (DFW) 1    2.69   1.08     3.45   0.00  0.82   8.04
North (DFW) 2    0.00   0.00     0.00   0.00  0.00   0.00
North (DFW) 3    0.10   3.99     0.00   0.00  0.00   4.10
North (DFW) 4    0.00   2.81     0.00   0.00  7.85  10.66
North (DFW) 5    0.00   0.00     0.00   0.00  0.00   0.00
North (DFW) 6    0.00   0.00     0.00   0.00  0.00   0.00
North (DFW) 7    1.22   0.46     0.00   0.00  0.00   1.69
North (DFW) 8    0.00   0.00     0.43   2.56  0.00   2.98
North (DFW) 9    0.00  11.36     0.00   0.00  0.00  11.36
Central 1        3.38   0.00     0.70   0.00  0.00   4.08
Central 2       16.52   0.00     0.00   3.11  0.11  19.74
South 1          8.36   2.11     1.00   0.00  0.00  11.46
South 2          0.00   1.52     2.09   3.37  0.00   6.99
South 3          3.28   3.26     0.41   0.00  0.00   6.95
South 4          6.19   0.00     0.69   0.00  0.00   6.87
Houston 1        0.05   0.00     0.00   0.00  0.00   0.06
Houston 2        2.25   5.02     2.21   0.00  0.00   9.48
Houston 3        0.00   0.56     0.61   0.00  0.00   1.17
Houston 4        0.00   3.86     0.07   2.20  0.00   6.12
Houston 5        0.35   0.00     1.96  10.95  0.00  13.25
Houston 6        0.53   0.00     0.00   0.00  0.00   0.54
```

`tables/01_least_cost_builds_per_zone.csv`

```
carrier        wind   CCGT  battery  solar  OCGT  total
bus                                                    
Central       19.90   0.00     0.70   3.11  0.11  23.82
Far West       4.99   0.00     0.53   0.00  0.00   5.52
Houston        3.19   9.44     4.85  13.15  0.00  30.63
North (DFW)    4.02  19.71     3.88   2.56  8.67  38.84
Panhandle      4.25   0.00     0.28   0.00  0.00   4.54
South         17.83   6.89     4.18   3.37  0.00  32.28
West           0.00   0.00     2.10   0.00  0.00   2.10
West Central   8.84   0.00     0.55   0.00  4.67  14.06
```

`tables/01_least_cost_tx_by_kind.csv`

```
               existing (GW, usable)  new (GW)  new (TW-km)
between zones                  63.48      0.71         0.10
within a zone                 122.45      2.32         0.53
```


## 2. Technology and transmission ranges within 5% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   2.2  73.9
EGS                    0.0   5.3
OCGT                   0.0  47.6
SMR                    0.0  11.3
nuclear                0.0   7.6
onwind                33.7  99.2
solar                  0.0  68.8
battery                0.0  61.3
transmission (TW-km)   0.0  10.8
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min     max
slack (%)               
0.00       0.628   0.628
0.01       0.324   0.966
0.10       0.000   1.839
0.25       0.000   2.611
0.50       0.000   3.392
1.00       0.000   4.457
3.00       0.000   7.822
5.00       0.000  10.834
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost        63.02  36.04    17.09  22.18     0.00        0.00  13.45   0.00                  0.63
min transmission  65.49  34.95    20.70  22.71     0.71        0.45  12.02   0.45                  0.00
max transmission  64.01  34.68    15.36  16.89     0.00        0.00  13.40   0.00                 10.83
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       17.087  17.087
0.01       16.409  17.587
0.10       14.571  19.381
0.25       12.475  21.668
0.50       10.078  24.810
1.00        6.748  30.216
3.00        0.000  47.794
5.00        0.000  61.286
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost   63.02  36.04    17.09  22.18     0.00        0.00  13.45   0.00                  0.63
min battery  68.60  42.61     0.00   7.38     0.51        0.35  20.44   0.34                  0.84
max battery  59.08  33.74    61.29  34.05     0.00        0.00  11.36   0.00                  0.40
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.011
0.10       0.0  0.111
0.25       0.0  0.276
0.50       0.0  0.550
1.00       0.0  1.093
3.00       0.0  3.234
5.00       0.0  5.329
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  nuclear  geothermal   OCGT  other  transmission (TW-km)
least cost  63.02  36.04    17.09  22.18     0.00        0.00  13.45   0.00                  0.63
min EGS     66.18  34.70    21.01  23.06     0.82        0.00  11.73   0.53                  0.49
max EGS     59.72  33.21    15.87  16.47     0.00        5.33  14.23   0.00                  0.88
```


## 4. Which corridors are always worth expanding? (at 5% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                                min    max  least cost
Houston 2 – Houston 3           0.0  14.00        0.00
North (DFW) 1 – North (DFW) 6   0.0  14.00        0.00
Houston 4 – Houston 6           0.0  14.00        0.00
Houston 1 – Houston 6           0.0  14.00        0.00
Houston 1 – Houston 4           0.0  14.00        0.00
South 1 – South 4               0.0  14.00        0.00
Central 1 – Central 2           0.0  14.00        0.00
Houston 3 – Houston 6           0.0  14.00        0.00
North (DFW) 7 – North (DFW) 9   0.0  14.00        0.00
Houston 1 – Houston 5           0.0  14.00        0.00
Houston 5 – Houston 6           0.0  14.00        0.00
North (DFW) 7 – North (DFW) 8   0.0  14.00        0.00
West Central 1 – Far West 1     0.0  14.00        0.00
North (DFW) 2 – North (DFW) 4   0.0  14.00        0.00
Houston 2 – Houston 5           0.0  14.00        0.00
Houston 1 – Houston 2           0.0  14.00        0.00
South 3 – South 4               0.0  14.00        0.79
Central 1 – Houston 5           0.0  14.00        0.00
Panhandle 1 – West 1            0.0  14.00        0.00
North (DFW) 4 – Central 2       0.0  14.00        0.00
Central 2 – South 2             0.0  14.00        0.00
West 1 – North (DFW) 3          0.0  14.00        0.00
North (DFW) 4 – North (DFW) 7   0.0  14.00        0.00
North (DFW) 5 – North (DFW) 9   0.0  14.00        0.00
Central 1 – Houston 2           0.0  14.00        0.00
West Central 1 – North (DFW) 7  0.0  14.00        0.00
South 3 – Houston 3             0.0  14.00        0.00
North (DFW) 2 – North (DFW) 9   0.0  14.00        0.00
North (DFW) 1 – North (DFW) 8   0.0  14.00        0.00
North (DFW) 5 – Houston 5       0.0  14.00        0.00
South 3 – Houston 2             0.0  14.00        0.71
North (DFW) 3 – North (DFW) 7   0.0  14.00        0.00
Panhandle 1 – North (DFW) 3     0.0  14.00        0.00
North (DFW) 4 – North (DFW) 9   0.0  14.00        0.00
Central 2 – South 3             0.0  14.00        0.00
North (DFW) 5 – North (DFW) 6   0.0  14.00        0.00
Houston 4 – Houston 5           0.0  14.00        0.00
South 2 – South 4               0.0  14.00        1.53
West 1 – Far West 1             0.0  14.00        0.00
North (DFW) 1 – North (DFW) 9   0.0  14.00        0.00
West Central 1 – South 2        0.0  14.00        0.00
South 2 – South 3               0.0  14.00        0.00
North (DFW) 2 – North (DFW) 5   0.0  14.00        0.00
West Central 1 – Central 2      0.0  14.00        0.00
North (DFW) 4 – Central 1       0.0  14.00        0.00
North (DFW) 1 – North (DFW) 5   0.0  14.00        0.00
Houston 2 – Houston 6           0.0  14.00        0.00
Central 1 – South 3             0.0  14.00        0.00
North (DFW) 7 – Central 2       0.0  14.00        0.00
West Central 1 – North (DFW) 3  0.0  14.00        0.00
North (DFW) 3 – North (DFW) 8   0.0  14.00        0.00
North (DFW) 8 – North (DFW) 9   0.0  14.00        0.00
West 1 – West Central 1         0.0  14.00        0.00
West 1 – North (DFW) 7          0.0  14.00        0.00
Panhandle 1 – North (DFW) 8     0.0  11.58        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 5% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min    max
EGS (GW)                    0.00  0.0   5.33
battery (GW)               17.09  0.0  61.29
transmission (TW-km)        0.63  0.0  10.83
```
