# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-18_fossil-age-40`, 2026-11-18T10:26:30: REM-30seg, solver highs, main slack 1%, repo 5cfc0f9, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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
coal                                279393.5                   29.3
hydrogen_ct                          95961.6                  201.3
nuclear                             465381.5                   11.5
offwind_floating                    378842.1                    0.0
onwind                              101734.3                    0.0
solar                                57101.1                    0.0
```


## 1. Least-cost 2050 system

![01_least_cost_grid](figures/01_least_cost_grid.png)

![01_least_cost_capacity](figures/01_least_cost_capacity.png)

Total cost $13.63 bn/yr, CO2 23.7 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      72.0             74.6
CCGT              47.0                 35.5                        0.0       11.5      17.0             28.5
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4       2.8             52.2
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 17.1                        0.0        8.9       0.0              8.9
coal              13.8                 12.1                        0.0        1.6       0.0              1.6
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  solar  total
bus                                     
Panhandle      6.91   0.00   0.00   6.91
West           3.12   0.00   0.00   3.12
West Central   0.00   0.00   0.00   0.00
Far West       1.30   0.00   0.00   1.30
North (DFW)    7.72  13.09   0.00  20.81
Central       15.16   0.00   0.00  15.16
South         31.84   0.00   0.00  31.84
Houston        5.99   3.94   2.82  12.75
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   3.9  26.6
CCGT-95CCS             0.0   2.1
EGS                    0.0   0.8
OCGT                   0.0  11.8
SMR                    0.0   0.6
coal                   0.0   0.8
hydrogen_ct            0.0   2.0
nuclear                0.0   0.5
offwind_floating       0.0   0.5
onwind                59.6  84.7
solar                  0.0  14.1
battery                0.0   2.5
transmission (TW-km)   0.1   4.4
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       2.268  2.268
0.01       2.091  2.478
0.10       1.698  3.141
0.25       1.347  3.572
0.50       0.856  3.889
1.00       0.135  4.409
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  solar  transmission (TW-km)
least cost        72.04  17.03   2.82                  2.27
min transmission  63.58  24.34  11.06                  0.13
max transmission  76.02  13.50   0.00                  4.41
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.025
0.10       0.0  0.250
0.25       0.0  0.624
0.50       0.0  1.248
1.00       0.0  2.496
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  OCGT  transmission (TW-km)
least cost   72.04  17.03      0.0   2.82  0.00                  2.27
min battery  78.10   7.31      0.0   0.00  5.29                  3.01
max battery  72.05  16.95      2.5   2.82  0.00                  2.29
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.008
0.10       0.0  0.081
0.25       0.0  0.204
0.50       0.0  0.407
1.00       0.0  0.814
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  solar  geothermal  OCGT  transmission (TW-km)
least cost  72.04  17.03   2.82        0.00  0.00                  2.27
min EGS     79.18  10.49   0.99        0.00  1.05                  3.12
max EGS     71.21  17.08   2.94        0.81  0.00                  2.02
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
Central – South             0.0  16.70        3.28
Panhandle – West            0.0  11.96        1.96
South – Houston             0.0  10.30        4.73
West – Far West             0.0   8.93        0.00
Central – Houston           0.0   7.67        0.00
West Central – Far West     0.0   5.40        0.00
West – West Central         0.0   3.65        0.00
North (DFW) – Central       0.0   2.05        0.00
West Central – South        0.0   1.93        0.00
Panhandle – North (DFW)     0.0   1.79        0.00
West – North (DFW)          0.0   1.42        0.00
West Central – Central      0.0   1.29        0.00
West Central – North (DFW)  0.0   1.03        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min   max
EGS (GW)                    0.00  0.00  0.81
battery (GW)                0.00  0.00  2.50
transmission (TW-km)        2.27  0.13  4.41
```
