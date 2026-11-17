# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-17_battery-life-20`, 2026-11-17T11:05:25: REM-30seg, solver highs, main slack 1%, repo 91e936e, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $10.88 bn/yr, CO2 56.7 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      36.9             39.4
CCGT              47.0                  0.0                        0.1       46.9       4.9             51.8
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4      13.4             62.8
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                  6.9                        3.4       15.6       0.0             15.6
coal              13.8                  2.7                       11.0        0.0       0.0              0.0
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                   0.0  11.6
CCGT-95CCS             0.0   0.8
EGS                    0.0   0.4
OCGT                   0.0   2.1
SMR                    0.0   0.4
coal                   0.0   0.5
hydrogen_ct            0.0   1.1
nuclear                0.0   0.3
offwind_floating       0.0   0.4
onwind                27.4  50.7
solar                  2.8  20.2
battery                0.0   2.0
transmission (TW-km)   0.0   1.3
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.025
0.10       0.0  0.229
0.25       0.0  0.497
0.50       0.0  0.851
1.00       0.0  1.350
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind  CCGT  solar  transmission (TW-km)
least cost        36.85  4.89  13.42                  0.00
min transmission  50.16  0.00  12.02                  0.00
max transmission  41.80  5.10   5.82                  1.35
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.020
0.10       0.0  0.196
0.25       0.0  0.490
0.50       0.0  0.981
1.00       0.0  1.961
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind  CCGT  battery  solar  transmission (TW-km)
least cost   36.85  4.89     0.00  13.42                  0.00
min battery  47.69  0.00     0.00  11.57                  0.11
max battery  36.90  4.87     1.96  13.43                  0.00
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.004
0.10       0.0  0.035
0.25       0.0  0.089
0.50       0.0  0.177
1.00       0.0  0.354
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind  CCGT  solar  geothermal  transmission (TW-km)
least cost  36.85  4.89  13.42        0.00                   0.0
min EGS     47.67  0.00  11.65        0.00                   0.0
max EGS     36.84  4.88  13.34        0.35                   0.0
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min   max  least cost
West – Far West             0.0  7.17         0.0
Central – Houston           0.0  5.38         0.0
Panhandle – West            0.0  4.87         0.0
West Central – Far West     0.0  4.36         0.0
Central – South             0.0  4.06         0.0
South – Houston             0.0  3.46         0.0
West – West Central         0.0  2.91         0.0
North (DFW) – Central       0.0  1.54         0.0
West Central – South        0.0  1.20         0.0
West – North (DFW)          0.0  1.19         0.0
Panhandle – North (DFW)     0.0  1.09         0.0
West Central – Central      0.0  1.04         0.0
West Central – North (DFW)  0.0  0.85         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost  min   max
EGS (GW)                     0.0  0.0  0.35
battery (GW)                 0.0  0.0  1.96
transmission (TW-km)         0.0  0.0  1.35
```
