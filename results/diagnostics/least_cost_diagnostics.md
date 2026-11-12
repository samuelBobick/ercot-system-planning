# Least-cost diagnostics

## light mode (REM-30seg): 30 snapshots covering 8760 h
Total system cost $12.41 bn/yr
Demand: 557 TWh/yr, peak 103.7 GW, mean 63.6 GW, min 43.3 GW

Capacity and dispatch by carrier:
```
                         capacity (GW)  generation (TWh)  capacity factor  mean availability (p_max_pu)
carrier                                                                                                
onwind                          83.576           256.369            0.350                         0.553
solar                           55.960           175.896            0.359                         0.385
CCGT                            52.225           119.092            0.260                         0.942
OCGT                            15.600            10.037            0.073                         0.947
hydro                            0.555             1.184            0.244                         0.144
oil                              0.887             0.020            0.003                         0.947
CCGT-95CCS                       0.000             0.000              NaN                         1.000
EGS                              0.000             0.000              NaN                         0.288
SMR                              0.000             0.000              NaN                         1.000
biomass                          0.195             0.000            0.000                         0.971
coal                             0.000             0.000              NaN                         0.938
hydrogen_ct                      0.000             0.000              NaN                         1.000
nuclear                          0.000             0.000              NaN                         0.986
offwind_floating                 0.000             0.000              NaN                         0.579
storage (net discharge)         25.626            -0.082              NaN                           NaN
```

Existing vs new generators (existing extendable units can retire economically; capital_cost is their FOM):
```
                           units  p_nom (GW)  p_nom_opt (GW)  capital/FOM ($/MW-yr, cap-weighted)  marginal ($/MWh, mean)  extendable
carrier          kind                                                                                                                
CCGT             existing    7.0       47.02           46.72                             26700.00                   20.98         1.0
                 new         7.0        0.00            5.51                            104959.36                   20.98         1.0
CCGT-95CCS       new         8.0        0.00            0.00                            176873.60                   29.44         1.0
EGS              new        44.0        0.00            0.00                            493077.56                    0.01         1.0
OCGT             existing    8.0       25.92           15.60                             22000.00                   36.20         1.0
                 new         8.0        0.00            0.00                             92601.09                   36.20         1.0
SMR              new         8.0        0.00            0.00                            422408.55                   10.09         1.0
biomass          existing    4.0        0.19            0.19                            412936.12                   87.89         0.0
coal             existing    4.0       13.76            0.00                             71300.00                   22.85         1.0
                 new         4.0        0.00            0.00                            279393.49                   22.85         1.0
hydro            existing   22.0        0.56            0.56                            245642.80                    0.01         0.0
hydrogen_ct      new         8.0        0.00            0.00                             95961.63                  201.29         1.0
nuclear          existing    2.0        5.14            0.00                            175000.00                   11.98         1.0
                 new        10.0        0.00            0.00                            465381.54                   11.49         1.0
offwind_floating new         3.0        0.00            0.00                            378842.06                    0.01         1.0
oil              existing    6.0        0.89            0.89                                 0.00                  207.53         0.0
onwind           existing   21.0       42.69           42.69                             25254.00                    0.01         0.0
                 new        71.0        0.00           40.88                            101734.33                    0.01         1.0
solar            existing   56.0       49.84           49.84                             12764.00                    0.01         0.0
                 new        75.0        0.00            6.12                             57101.07                    0.01         1.0
```

OCGT (all units, 15.6 GW): runs >1% of capacity in 3077 h/yr; output above 50% of capacity in 506 h/yr; max output 14.2 GW

CCGT (all units, 52.2 GW): runs >1% of capacity in 8760 h/yr; output above 50% of capacity in 1650 h/yr; max output 49.5 GW

Top-10 net-load snapshots:
```
                            load (GW)  wind+solar (GW)  net load (GW)  OCGT (GW)  CCGT (GW)  storage (GW)  hours represented
period timestep                                                                                                             
2050   2050-09-05 23:00:00      103.7             39.9           63.8       14.2       49.5           0.5               86.0
       2050-06-01 00:00:00       85.7             25.3           60.4       13.3       47.1           0.2              191.0
       2050-09-01 00:00:00       93.2             33.8           59.4       10.4       49.5           0.0              119.0
       2050-06-29 23:00:00       99.6             42.3           57.2       10.0       47.1           0.4              110.0
       2050-05-04 23:00:00       84.9             34.6           50.2        1.7       49.0           0.2              240.0
       2050-01-01 00:00:00       65.6             25.5           40.1        1.7       38.8           0.1              310.0
       2050-06-08 23:00:00       75.7             42.4           33.3        1.6       32.1           0.0              254.0
       2050-04-16 23:00:00       60.2             29.6           30.6        1.7       28.9           0.4              110.0
       2050-03-29 23:00:00       62.0             34.1           27.9        1.7       26.6           0.2              230.0
       2050-11-13 22:00:00       53.4             27.0           26.4        0.9       26.0           0.1              145.0
```

Load-weighted mean price $22.3/MWh; max snapshot price $253/MWh

## full mode (REM-3h): 2920 snapshots covering 8760 h
Total system cost $13.99 bn/yr
Demand: 544 TWh/yr, peak 109.7 GW, mean 62.0 GW, min 34.9 GW

Capacity and dispatch by carrier:
```
                         capacity (GW)  generation (TWh)  capacity factor  mean availability (p_max_pu)
carrier                                                                                                
CCGT                            57.082           218.842            0.438                         0.942
onwind                          80.884           210.314            0.297                         0.510
solar                           51.108           112.386            0.251                         0.253
OCGT                            17.793             9.728            0.062                         0.947
hydro                            0.555             1.058            0.218                         0.129
oil                              0.887             0.003            0.000                         0.947
CCGT-95CCS                       0.000             0.000            0.413                         1.000
EGS                              0.000             0.000            0.145                         0.268
SMR                              0.000             0.000            0.573                         1.000
biomass                          0.195             0.000            0.000                         0.971
coal                             0.000             0.000            0.580                         0.938
hydrogen_ct                      0.000             0.000            0.048                         1.000
nuclear                          0.000             0.000            0.649                         0.986
offwind_floating                 0.000             0.000            0.338                         0.573
storage (net discharge)         25.626            -1.898              NaN                           NaN
```

Existing vs new generators (existing extendable units can retire economically; capital_cost is their FOM):
```
                           units  p_nom (GW)  p_nom_opt (GW)  capital/FOM ($/MW-yr, cap-weighted)  marginal ($/MWh, mean)  extendable
carrier          kind                                                                                                                
CCGT             existing    7.0       47.02           46.72                             26700.00                   20.98         1.0
                 new         7.0        0.00           10.36                            104959.36                   20.98         1.0
CCGT-95CCS       new         8.0        0.00            0.00                            176873.60                   29.44         1.0
EGS              new        44.0        0.00            0.00                            493077.56                    0.01         1.0
OCGT             existing    8.0       25.92           17.79                             22000.00                   36.20         1.0
                 new         8.0        0.00            0.00                             92601.09                   36.20         1.0
SMR              new         8.0        0.00            0.00                            422408.55                   10.09         1.0
biomass          existing    4.0        0.19            0.19                            412936.12                   87.89         0.0
coal             existing    4.0       13.76            0.00                             71300.00                   22.85         1.0
                 new         4.0        0.00            0.00                            279393.49                   22.85         1.0
hydro            existing   22.0        0.56            0.56                            245642.80                    0.01         0.0
hydrogen_ct      new         8.0        0.00            0.00                             95961.63                  201.29         1.0
nuclear          existing    2.0        5.14            0.00                            175000.00                   11.98         1.0
                 new        10.0        0.00            0.00                            465381.54                   11.49         1.0
offwind_floating new         3.0        0.00            0.00                            378842.06                    0.01         1.0
oil              existing    6.0        0.89            0.89                                 0.00                  207.53         0.0
onwind           existing   21.0       42.69           42.69                             25254.00                    0.01         0.0
                 new        71.0        0.00           38.19                            101734.33                    0.01         1.0
solar            existing   56.0       49.84           49.84                             12764.00                    0.01         0.0
                 new        75.0        0.00            1.27                             57101.07                    0.01         1.0
```

OCGT (all units, 17.8 GW): runs >1% of capacity in 4821 h/yr; output above 50% of capacity in 120 h/yr; max output 15.1 GW

CCGT (all units, 57.1 GW): runs >1% of capacity in 8373 h/yr; output above 50% of capacity in 3468 h/yr; max output 54.1 GW

Top-10 net-load snapshots:
```
                   load (GW)  wind+solar (GW)  net load (GW)  OCGT (GW)  CCGT (GW)  storage (GW)  hours represented
period timestep                                                                                                    
2050   2050-06-29       97.6             18.9           78.8       15.1       51.6          12.4                3.0
       2050-09-05       92.5             14.6           77.9       13.4       54.1          10.9                3.0
       2050-08-11       98.3             22.5           75.8       13.2       51.6          11.7                3.0
       2050-06-28      101.2             25.5           75.7       13.2       51.6          11.5                3.0
       2050-08-12       88.9             14.4           74.5       13.2       51.6          10.3                3.0
       2050-07-26       91.7             17.2           74.5       13.1       51.6          10.3                3.0
       2050-09-29       77.0              2.6           74.4       10.9       54.1           9.9                3.0
       2050-07-07       89.6             15.5           74.1       13.1       51.6           9.9                3.0
       2050-08-03      100.4             26.9           73.5       13.2       51.6           9.4                3.0
       2050-08-02       99.8             26.4           73.4       13.4       51.6           9.1                3.0
```

Load-weighted mean price $26.8/MWh; max snapshot price $2,425/MWh