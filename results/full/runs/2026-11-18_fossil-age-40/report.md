# ERCOT system planning: full mode (REM-3h)

Run `2026-11-18_fossil-age-40`, 2026-11-18T11:57:34: REM-3h, solver gurobi, main slack 1%, repo 5cfc0f9, PyPSA-USA 3d67e20. All settings: [run_settings.yaml](run_settings.yaml)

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

Total cost $17.37 bn/yr, CO2 51.5 Mt/yr

`tables/01_least_cost_capacity.csv`

```
            today (GW)  retired by age (GW)  retired economically (GW)  kept (GW)  new (GW)  2050 total (GW)
carrier                                                                                                     
wind              42.7                 40.2                        0.0        2.5      58.9             61.4
CCGT              47.0                 35.5                        0.0       11.5      27.6             39.1
battery           25.6                 25.6                        0.0        0.0      10.4             10.4
solar             49.8                  0.4                        0.0       49.4       9.2             58.6
nuclear            5.1                  2.7                        0.0        2.4       0.0              2.4
geothermal         0.0                  0.0                        0.0        0.0       0.0              0.0
OCGT              25.9                 17.1                        0.0        8.9       9.3             18.1
coal              13.8                 12.1                        0.0        1.6       0.0              1.6
other              1.6                  0.8                        0.0        0.8       0.0              0.8
```

Retired by age: build year + lifetime falls before 2050, so PyPSA doesn't dispatch the plant. Retired economically: still in service, but the model chose not to keep it (saving its fixed O&M).

![01_least_cost_zone_builds](figures/01_least_cost_zone_builds.png)

`tables/01_least_cost_zone_builds.csv`

```
carrier        wind   CCGT  battery  solar  OCGT  total
bus                                                    
Panhandle      5.03   0.00     0.00   0.00  0.00   5.03
West           0.00   0.00     0.00   0.00  1.59   1.59
West Central   0.00   0.00     0.00   0.00  2.79   2.79
Far West       0.80   0.00     0.00   0.00  0.00   0.80
North (DFW)    5.09  16.17     3.12   0.00  0.00  24.38
Central       19.88   0.00     2.43   0.00  4.88  27.19
South         21.85   0.00     1.81   0.00  0.00  23.66
Houston        6.24  11.47     3.02   9.17  0.00  29.90
```


## 2. Technology and transmission ranges within 1% of least cost (MGA)

![02_tech_ranges](figures/02_tech_ranges.png)

`tables/02_tech_ranges.csv`

```
                       min   max
CCGT                  13.2  44.0
CCGT-95CCS             0.0   2.7
EGS                    0.0   1.5
OCGT                   0.0  23.3
SMR                    0.0   0.9
coal                   0.0   1.0
hydrogen_ct            0.0   9.9
nuclear                0.0   0.7
offwind_floating       0.0   0.6
onwind                47.8  71.7
solar                  0.0  24.5
battery                1.5  19.6
transmission (TW-km)   0.0   1.6
```


## 3. How much transmission is near-optimal, and what substitutes for it?

![03_transmission_slack_sweep](figures/03_transmission_slack_sweep.png)

`tables/03_transmission_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.024
0.10       0.0  0.231
0.25       0.0  0.509
0.50       0.0  0.907
1.00       0.0  1.636
```

![03_transmission_grid](figures/03_transmission_grid.png)

![03_transmission_builds](figures/03_transmission_builds.png)

`tables/03_transmission_builds.csv`

```
carrier            wind   CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost        58.89  27.64    10.37   9.17        0.00  9.27   0.00                  0.00
min transmission  59.91  27.28    10.79  10.04        0.17  8.52   0.36                  0.00
max transmission  59.72  27.62     9.42   6.87        0.00  9.42   0.00                  1.64
```


## 3. How much battery is near-optimal, and what substitutes for it?

![03_battery_slack_sweep](figures/03_battery_slack_sweep.png)

`tables/03_battery_slack_sweep.csv`

```
              min     max
slack (%)                
0.00       10.374  10.374
0.01        9.414  11.016
0.10        7.417  12.516
0.25        5.597  14.147
0.50        4.098  15.990
1.00        1.475  19.564
```

![03_battery_grid](figures/03_battery_grid.png)

![03_battery_builds](figures/03_battery_builds.png)

`tables/03_battery_builds.csv`

```
carrier       wind   CCGT  battery  solar   OCGT  other  transmission (TW-km)
least cost   58.89  27.64    10.37   9.17   9.27   0.00                   0.0
min battery  61.15  30.02     1.48   3.93  14.42   0.72                   0.0
max battery  57.40  27.04    19.56  12.90   7.43   0.00                   0.0
```


## 3. How much EGS is near-optimal, and what substitutes for it?

![03_EGS_slack_sweep](figures/03_EGS_slack_sweep.png)

`tables/03_EGS_slack_sweep.csv`

```
           min    max
slack (%)            
0.00       0.0  0.000
0.01       0.0  0.015
0.10       0.0  0.150
0.25       0.0  0.376
0.50       0.0  0.750
1.00       0.0  1.484
```

![03_EGS_grid](figures/03_EGS_grid.png)

![03_EGS_builds](figures/03_EGS_builds.png)

`tables/03_EGS_builds.csv`

```
carrier      wind   CCGT  battery  solar  geothermal  OCGT  other  transmission (TW-km)
least cost  58.89  27.64    10.37   9.17        0.00  9.27   0.00                  0.00
min EGS     60.11  27.10    10.98  10.32        0.00  8.43   0.51                  0.02
max EGS     57.89  27.15     9.82   7.13        1.48  9.47   0.00                  0.00
```


## 4. Which corridors are always worth expanding? (at 1% slack)

![04_corridor_ranges](figures/04_corridor_ranges.png)

`tables/04_corridor_ranges.csv`

```
                            min    max  least cost
West – Far West             0.0  11.38         0.0
Central – South             0.0   9.16         0.0
Panhandle – West            0.0   7.81         0.0
West Central – Far West     0.0   6.85         0.0
Central – Houston           0.0   4.98         0.0
South – Houston             0.0   4.79         0.0
West – West Central         0.0   4.65         0.0
North (DFW) – Central       0.0   2.54         0.0
West Central – South        0.0   2.10         0.0
West – North (DFW)          0.0   1.80         0.0
Panhandle – North (DFW)     0.0   1.78         0.0
West Central – Central      0.0   1.62         0.0
West Central – North (DFW)  0.0   1.31         0.0
```


## 5. Trade-off between transmission, storage and clean firm (at 1% slack)

![05_near_opt_space](figures/05_near_opt_space.png)

`tables/05_near_opt_space.csv`

```
                      least cost   min    max
EGS (GW)                    0.00  0.00   1.48
battery (GW)               10.37  1.48  19.56
transmission (TW-km)        0.00  0.00   1.64
```
