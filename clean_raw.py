from numpy import int64
import pandas as pd

f1Data = pd.read_csv ( 'Formula1LapData.csv' )

###### PRE CLEAN DATA OVERVIEW ######

    # Dataset shape:
    # (58861, 11)

    # Dataset info:
    # <class 'pandas.core.frame.DataFrame'>
    # RangeIndex: 58861 entries, 0 to 58860
    # Data columns (total 11 columns):
    #  #   Column         Non-Null Count  Dtype  
    # ---  ------         --------------  -----  
    #  0   season         58861 non-null  int64  
    #  1   event_name     58861 non-null  object 
    #  2   circuit        58861 non-null  object 
    #  3   session_type   58861 non-null  object 
    #  4   driver         58728 non-null  object 
    #  5   driver_number  58728 non-null  float64
    #  6   lap_number     58861 non-null  int64  
    #  7   lap_duration   50418 non-null  float64
    #  8   compound       57338 non-null  object 
    #  9   tyre_age       57222 non-null  float64
    #  10  stint_number   57425 non-null  float64
    # dtypes: float64(4), int64(2), object(5)
    # memory usage: 4.9+ MB
    # None

    # Statistical Overview(Numerics)

    #              season  driver_number    lap_number  lap_duration      tyre_age  stint_number
    # count  58861.000000   58728.000000  58861.000000  50418.000000  57222.000000  57425.000000
    # mean    2025.702927      31.411252     19.658450    104.631653      9.512635      2.485625
    # std        0.672293      25.328772     16.408828     73.333423      8.405888      1.365144
    # min     2023.000000       1.000000      1.000000     66.113000      0.000000      1.000000
    # 25%     2026.000000      11.000000      7.000000     84.626000      3.000000      1.000000
    # 50%     2026.000000      23.000000     15.000000     96.655000      7.000000      2.000000
    # 75%     2026.000000      44.000000     27.000000    108.439000     13.000000      3.000000
    # max     2026.000000      97.000000    157.000000   3500.164000     67.000000      9.000000

    # Statistical overview (All)
    #               season           event_name circuit session_type driver  driver_number    lap_number  lap_duration compound      tyre_age  stint_number
    # count   58861.000000                58861   58861        58861  58728   58728.000000  58861.000000  50418.000000    57338  57222.000000  57425.000000
    # unique           NaN                   20      21            8     64            NaN           NaN           NaN        5           NaN           NaN
    # top              NaN  Japanese Grand Prix  Suzuka            R    LEC            NaN           NaN           NaN     SOFT           NaN           NaN
    # freq             NaN                 7361    7361        23567   1821            NaN           NaN           NaN    22667           NaN           NaN
    # mean     2025.702927                  NaN     NaN          NaN    NaN      31.411252     19.658450    104.631653      NaN      9.512635      2.485625
    # std         0.672293                  NaN     NaN          NaN    NaN      25.328772     16.408828     73.333423      NaN      8.405888      1.365144
    # min      2023.000000                  NaN     NaN          NaN    NaN       1.000000      1.000000     66.113000      NaN      0.000000      1.000000
    # 25%      2026.000000                  NaN     NaN          NaN    NaN      11.000000      7.000000     84.626000      NaN      3.000000      1.000000
    # 50%      2026.000000                  NaN     NaN          NaN    NaN      23.000000     15.000000     96.655000      NaN      7.000000      2.000000
    # 75%      2026.000000                  NaN     NaN          NaN    NaN      44.000000     27.000000    108.439000      NaN     13.000000      3.000000
    # max      2026.000000                  NaN     NaN          NaN    NaN      97.000000    157.000000   3500.164000      NaN     67.000000      9.000000

    # Missing values per column: 
    # season              0
    # event_name          0
    # circuit             0
    # session_type        0
    # driver            133
    # driver_number     133
    # lap_number          0
    # lap_duration     8443
    # compound         1523
    # tyre_age         1639
    # stint_number     1436
    # dtype: int64

    # Duplicate rows in dataset: 0


##### Data cleaning #######

## Clean duplicates
cleaned_f1Data = f1Data.drop_duplicates ( keep = 'first' ).copy() #There are no duplicate rows, but this is for data integrity in case of a future duplicate

## fill in empty values

cleaned_f1Data['season'] = cleaned_f1Data['season'].fillna ( 0 )
cleaned_f1Data['event_name'] = cleaned_f1Data['event_name'].fillna ( 'Unknown' )
cleaned_f1Data['circuit'] = cleaned_f1Data['circuit'].fillna ( 'Unknown' )
cleaned_f1Data['session_type'] = cleaned_f1Data['session_type'].fillna ( 'Unknown' )
cleaned_f1Data['driver'] = cleaned_f1Data['driver'].fillna ( 'Unknown' )
cleaned_f1Data['driver_number'] = cleaned_f1Data['driver_number'].fillna ( 0 ) # 0 for driver numbers as they have not been allowed to use #0 since 2014 and all data is past then
cleaned_f1Data['lap_number'] = cleaned_f1Data['lap_number'].fillna ( 0 )
cleaned_f1Data['lap_duration'] = cleaned_f1Data['lap_duration'].fillna ( 0 )
cleaned_f1Data['tyre_age'] = cleaned_f1Data['tyre_age'].fillna ( 0 )
cleaned_f1Data['compound'] = cleaned_f1Data['compound'].fillna ( 'Unknown' )
#change name to american spelling
cleaned_f1Data = cleaned_f1Data.rename ( columns = { 'tyre_age' : 'tire_age' } )
cleaned_f1Data['stint_number'] = cleaned_f1Data['stint_number'].fillna ( 0 )

### FILTERING AND AGGREGATION ### 

    ## delete rows where the event_name is 'unknown'. This is because it is lap data from testing, not a real event.
    ## these rows also lack many other important data points so there is no point to use them for analysis.
cleaned_f1Data = cleaned_f1Data[(cleaned_f1Data['event_name'] != 'Unknown') & (cleaned_f1Data['event_name'] != 'Pre-Season Testing')]

### EXPORTING CLEANED DATA ###
cleaned_f1Data ['season'] = cleaned_f1Data ['season'].astype ( int )
cleaned_f1Data ['event_name'] = cleaned_f1Data ['event_name'].astype ( str )
cleaned_f1Data ['circuit'] = cleaned_f1Data ['circuit'].astype ( str )
cleaned_f1Data ['session_type'] = cleaned_f1Data ['session_type'].astype ( str )
# cleaned_f1Data ['driver'] = cleaned_f1Data ['driver'].astype ( str )
cleaned_f1Data ['driver_number'] = cleaned_f1Data ['driver_number'].astype ( float )
cleaned_f1Data ['lap_number'] = cleaned_f1Data ['lap_number'].astype ( int )
cleaned_f1Data ['lap_duration'] = cleaned_f1Data ['lap_duration'].astype ( float )
cleaned_f1Data ['compound'] = cleaned_f1Data ['compound'].astype ( str )
cleaned_f1Data ['tire_age'] = cleaned_f1Data ['tire_age'].astype ( float )
cleaned_f1Data ['stint_number'] = cleaned_f1Data ['stint_number'].astype ( int )

cleaned_f1Data.to_csv ( 
    'Cleaned_Formula1LapData.csv', 
    index = False,
    encoding = 'utf-8',
    lineterminator = '\n',
    float_format = '%.3f'
)

#### DATA AFTER CLEANING ####

# Dataset shape:
# (57585, 11)

# Dataset info:
# <class 'pandas.core.frame.DataFrame'>
# RangeIndex: 57585 entries, 0 to 57584
# Data columns (total 11 columns):
#  #   Column         Non-Null Count  Dtype  
# ---  ------         --------------  -----  
#  0   season         57585 non-null  int64  
#  1   event_name     57585 non-null  object 
#  2   circuit        57585 non-null  object 
#  3   session_type   57585 non-null  object 
#  4   driver         57585 non-null  object 
#  5   driver_number  57585 non-null  float64
#  6   lap_number     57585 non-null  int64  
#  7   lap_duration   49150 non-null  float64
#  8   compound       57585 non-null  object 
#  9   tire_age       57222 non-null  float64
#  10  stint_number   57585 non-null  int64  
# dtypes: float64(3), int64(3), object(5)
# memory usage: 4.8+ MB
# None

# Statistical Overview(Numerics)

#              season  driver_number    lap_number  lap_duration      tire_age  stint_number
# count  57585.000000   57585.000000  57585.000000  49150.000000  57222.000000  57585.000000
# mean    2025.762820      31.406165     19.238013    101.750861      9.512635      2.478718
# std        0.544533      25.375040     15.764428     44.787168      8.405888      1.369510
# min     2024.000000       0.000000      1.000000     66.113000      0.000000      0.000000
# 25%     2026.000000      11.000000      7.000000     84.353750      3.000000      1.000000
# 50%     2026.000000      23.000000     15.000000     96.405500      7.000000      2.000000
# 75%     2026.000000      44.000000     26.000000    108.143000     13.000000      3.000000
# max     2026.000000      97.000000    136.000000   1351.924000     67.000000      9.000000

# Statistical overview (All)
#               season           event_name circuit session_type driver  driver_number    lap_number  lap_duration compound      tire_age  stint_number
# count   57585.000000                57585   57585        57585  57585   57585.000000  57585.000000  49150.000000    57585  57222.000000  57585.000000
# unique           NaN                   19      20            8     64            NaN           NaN           NaN        6           NaN           NaN
# top              NaN  Japanese Grand Prix  Suzuka            R    LEC            NaN           NaN           NaN     SOFT           NaN           NaN
# freq             NaN                 7361    7361        23567   1821            NaN           NaN           NaN    22667           NaN           NaN
# mean     2025.762820                  NaN     NaN          NaN    NaN      31.406165     19.238013    101.750861      NaN      9.512635      2.478718
# std         0.544533                  NaN     NaN          NaN    NaN      25.375040     15.764428     44.787168      NaN      8.405888      1.369510
# min      2024.000000                  NaN     NaN          NaN    NaN       0.000000      1.000000     66.113000      NaN      0.000000      0.000000
# 25%      2026.000000                  NaN     NaN          NaN    NaN      11.000000      7.000000     84.353750      NaN      3.000000      1.000000
# 50%      2026.000000                  NaN     NaN          NaN    NaN      23.000000     15.000000     96.405500      NaN      7.000000      2.000000
# 75%      2026.000000                  NaN     NaN          NaN    NaN      44.000000     26.000000    108.143000      NaN     13.000000      3.000000
# max      2026.000000                  NaN     NaN          NaN    NaN      97.000000    136.000000   1351.924000      NaN     67.000000      9.000000

# Missing values per column: season              0
# event_name          0
# circuit             0
# session_type        0
# driver              0
# driver_number       0
# lap_number          0
# lap_duration     8435
# compound            0
# tire_age          363
# stint_number        0
# dtype: int64

# Duplicate rows in dataset: 0

#        season                event_name                   circuit session_type driver  driver_number  lap_number  lap_duration compound  tire_age  stint_number
# 2        2024     Australian Grand Prix                 Melbourne            Q      1            1.0           3           NaN     SOFT       3.0             1
# 8        2024     Australian Grand Prix                 Melbourne            Q      1            1.0           9           NaN     SOFT       9.0             3
# 14       2024     Australian Grand Prix                 Melbourne            Q      1            1.0          15           NaN     SOFT       6.0             5
# 17       2024     Australian Grand Prix                 Melbourne            Q      1            1.0          18           NaN     SOFT       3.0             6
# 20       2024     Australian Grand Prix                 Melbourne            Q      1            1.0          21           NaN     SOFT       3.0             7
# ...       ...                       ...                       ...          ...    ...            ...         ...           ...      ...       ...           ...
# 56402    2026  United States Grand Prix  United States Grand Prix            Q    PIA           81.0           6       118.742  Unknown       NaN             0
# 56412    2026  United States Grand Prix  United States Grand Prix            Q    BEA           87.0           7       110.999  Unknown       NaN             0
# 57287    2026  United States Grand Prix  United States Grand Prix            R    COL           43.0          36           NaN  Unknown       NaN             0
# 57503    2026  United States Grand Prix  United States Grand Prix            R    BOT           77.0          49           NaN  Unknown       NaN             0
# 57584    2026  United States Grand Prix  United States Grand Prix            R    BEA           87.0          25           NaN  Unknown       NaN             0

# [8653 rows x 11 columns]
