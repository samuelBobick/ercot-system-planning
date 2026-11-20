# ERCOT system planning: light mode (REM-30seg)

Run `2026-11-19_atb-lifetimes`, 2026-11-19T10:38:19: REM-30seg, solver highs, main slack 1%, repo 02190a4, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $14.36 bn/yr, CO2 22.0 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      72.5             75.0
CCGT              47.0                 42.3                        0.0        4.7      27.0             31.7
battery           25.6                 25.6                        0.0        0.0       0.0              0.0
solar             49.8                  0.4                        0.0       49.4       3.0             52.4
nuclear            5.1                  2.7                        2.4        0.0       0.0              0.0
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
Panhandle      6.02   0.00   0.00   6.02
West           4.26   0.00   0.00   4.26
West Central   0.00   0.00   0.00   0.00
Far West       0.00   0.00   0.00   0.00
North (DFW)    7.72  20.37   0.00  28.08
Central       15.61   0.00   0.00  15.61
South         32.91   0.00   0.00  32.91
Houston        5.99   6.64   3.03  15.66
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  11.9  36.9
CCGT-95CCS             0.0   2.2
EGS                    0.0   0.9
OCGT                   0.0  13.7
SMR                    0.0   0.6
coal                   0.0   0.8
hydrogen_ct            0.0   2.1
nuclear                0.0   0.5
offwind_floating       0.0   0.5
onwind                59.2  86.0
solar                  0.0  15.1
battery                0.0   2.6
transmission (TW-km)   0.0   4.3
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
             min    max
slack (%)              
0.00       2.123  2.123
0.01       2.018  2.303
0.10       1.603  2.960
0.25       1.193  3.457
0.50       0.663  3.781
1.00       0.048  4.340
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  solar  transmission (TW-km)
least cost        72.50  27.01   3.03                  2.12
min transmission  64.21  34.09  11.05                  0.05
max transmission  76.26  23.71   0.00                  4.34
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.026
0.10       0.0  0.263
0.25       0.0  0.658
0.50       0.0  1.316
1.00       0.0  2.632
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar  transmission (TW-km)
least cost   72.50  27.01     0.00   3.03                  2.12
min battery  83.84  19.00     0.00   0.00                  3.35
max battery  72.46  27.02     2.63   2.82                  2.12
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.009
0.10       0.0  0.086
0.25       0.0  0.215
0.50       0.0  0.429
1.00       0.0  0.857
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  solar  geothermal  transmission (TW-km)
least cost  72.50  27.01   3.03        0.00                  2.12
min EGS     82.20  20.10   0.00        0.00                  3.23
max EGS     71.65  27.06   3.05        0.86                  1.86
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
Central – South             0.0  16.23        3.25
Panhandle – West            0.0  11.75        1.11
South – Houston             0.0  10.37        4.73
West – Far West             0.0   9.41        0.00
Central – Houston           0.0   7.86        0.00
West Central – Far West     0.0   5.67        0.00
West – West Central         0.0   3.84        0.00
North (DFW) – Central       0.0   2.19        0.00
West Central – South        0.0   2.07        0.00
Panhandle – North (DFW)     0.0   1.87        0.00
West – North (DFW)          0.0   1.49        0.00
West Central – Central      0.0   1.37        0.00
West Central – North (DFW)  0.0   1.08        0.00
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min   max
EGS (GW)                    0.00  0.00  0.86
battery (GW)                0.00  0.00  2.63
transmission (TW-km)        2.12  0.05  4.34
```
