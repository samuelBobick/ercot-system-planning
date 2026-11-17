# ERCOT system planning: full mode (REM-3h)

Run `2026-11-17_battery-life-20`, 2026-11-17T12:49:59: REM-3h, solver gurobi, main slack 1%, repo 91e936e, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $13.08 bn/yr, CO2 102.2 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      40.8             43.3
CCGT              47.0                  0.0                        0.0       47.0      14.6             61.6
battery           25.6                 25.6                        0.0        0.0       0.4              0.4
solar             49.8                  0.4                        0.0       49.4       0.8             50.2
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        0.0       19.0       0.0             19.0
coal              13.8                  2.7                        8.6        2.4       0.0              2.4
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   7.6  19.7
CCGT-95CCS             0.0   1.3
EGS                    0.0   0.4
OCGT                   0.0   3.6
SMR                    0.0   0.6
coal                   0.0   0.7
hydrogen_ct            0.0   3.1
nuclear                0.0   0.5
offwind_floating       0.0   0.5
onwind                29.2  52.6
solar                  0.0  11.5
battery                0.0   9.2
transmission (TW-km)   0.0   2.3
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       0.437  0.437
0.01       0.291  0.553
0.10       0.152  0.906
0.25       0.011  1.207
0.50       0.000  1.599
1.00       0.000  2.304
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  geothermal  transmission (TW-km)
least cost        40.79  14.60     0.37   0.84        0.00                  0.44
min transmission  42.65  12.85     1.09   1.76        0.07                  0.00
max transmission  38.94  16.22     0.00   0.00        0.00                  2.30
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       0.374  0.374
0.01       0.000  1.370
0.10       0.000  2.865
0.25       0.000  4.389
0.50       0.000  6.368
1.00       0.000  9.204
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost   40.79  14.60     0.37   0.84        0.00  0.00   0.00                  0.44
min battery  41.17  14.63     0.00   1.58        0.11  0.07   0.07                  0.42
max battery  36.49  12.16     9.20   2.94        0.00  0.00   0.00                  0.25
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
0.50       0.0  0.220
1.00       0.0  0.440
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost  40.79  14.60     0.37   0.84        0.00   0.0   0.00                  0.44
min EGS     40.64  14.23     1.49   1.84        0.00   0.1   0.08                  0.37
max EGS     40.61  14.61     0.37   0.81        0.44   0.0   0.00                  0.44
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min   max  least cost
West – Far West             0.0  8.57        0.00
Panhandle – West            0.0  7.44        1.61
Central – South             0.0  6.89        0.00
Central – Houston           0.0  5.88        0.67
South – Houston             0.0  5.66        0.00
West Central – Far West     0.0  5.58        0.00
West – West Central         0.0  3.71        0.00
West – North (DFW)          0.0  2.91        0.00
West Central – South        0.0  1.95        0.00
North (DFW) – Central       0.0  1.87        0.00
Panhandle – North (DFW)     0.0  1.83        0.00
West Central – Central      0.0  1.64        0.00
West Central – North (DFW)  0.0  1.26        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                    0.00  0.0  0.44
battery (GW)                0.37  0.0  9.20
transmission (TW-km)        0.44  0.0  2.30
```
