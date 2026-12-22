from numpy import int64
import pandas as pd

f1Data = pd.read_csv ( 'Formula1LapData.csv' )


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
cleaned_f1Data['compound'] = cleaned_f1Data['compound'].replace ( 'Unknown', "Full Wet" )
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
cleaned_f1Data ['driver'] = cleaned_f1Data ['driver'].astype ( str )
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