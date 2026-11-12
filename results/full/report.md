# ERCOT system planning: full mode (REM-3h)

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
CCGT                                104959.4                   17.2
CCGT-95CCS                          176873.6                   29.4
EGS                                 493077.6                    0.0
OCGT                                 92601.1                   30.8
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

Total cost $12.90 bn/yr, CO2 239.3 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  kept (GW)  new (GW)
carrier                                    
wind              42.7       42.7       9.7
CCGT              47.0       37.6       0.0
battery           25.6       25.6       0.0
solar             49.8       49.8       0.0
nuclear            5.1        0.0       0.0
geothermal         0.0        0.0       0.0
OCGT              25.9       12.0      37.4
coal              13.8        0.0       0.0
other              1.6        1.6       0.0
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   0.0  12.3
CCGT-95CCS             0.0   0.9
EGS                    0.0   0.3
OCGT                  19.6  48.3
SMR                    0.0   0.5
coal                   0.0   0.6
hydrogen_ct            0.0   1.7
nuclear                0.0   0.4
offwind_floating       0.0   0.4
onwind                 0.0  28.2
solar                  0.0  11.4
battery                0.0   2.5
transmission (TW-km)   6.9  26.4
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       18.118  18.118
0.01       17.098  19.132
0.10       14.758  20.971
0.25       12.347  22.555
0.50        9.661  24.232
1.00        6.923  26.398
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind  solar   OCGT  transmission (TW-km)
least cost         9.68   0.00  37.42                 18.12
min transmission  24.45   2.28  22.80                  6.92
max transmission   0.36   0.00  46.65                 26.40
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.026
0.10       0.0  0.259
0.25       0.0  0.637
0.50       0.0  1.260
1.00       0.0  2.493
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind  CCGT  battery  solar  geothermal   OCGT  transmission (TW-km)
least cost    9.68  0.00     0.00   0.00        0.00  37.42                 18.12
min battery  11.33  0.06     0.00   1.23        0.08  36.04                 17.01
max battery   9.58  0.00     2.49   0.00        0.00  37.31                 18.17
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.003
0.10       0.0  0.031
0.25       0.0  0.078
0.50       0.0  0.157
1.00       0.0  0.313
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind  CCGT  battery  solar  geothermal   OCGT  other  transmission (TW-km)
least cost   9.68  0.00      0.0   0.00        0.00  37.42   0.00                 18.12
min EGS     11.11  0.07      0.3   1.23        0.00  36.35   0.05                 17.24
max EGS      9.66  0.00      0.0   0.00        0.31  37.31   0.00                 18.03
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                             min    max  least cost
Panhandle – West            3.34  34.12       18.43
Panhandle – North (DFW)     0.00  30.06       13.36
West – Far West             0.00  23.77        0.00
West Central – Far West     0.00  22.05        3.32
West – West Central         0.00  20.44        7.15
West Central – South        0.00  20.02       10.47
West Central – Central      0.00  15.89        0.00
North (DFW) – Central       0.00  15.08        0.86
West – North (DFW)          0.00  12.28        0.00
Central – Houston           0.00  11.26        5.25
South – Houston             0.00   9.06        0.00
Central – South             0.00   8.72        0.00
West Central – North (DFW)  0.00   2.54        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min    max
EGS (GW)                    0.00  0.00   0.31
battery (GW)                0.00  0.00   2.49
transmission (TW-km)       18.12  6.92  26.40
```
