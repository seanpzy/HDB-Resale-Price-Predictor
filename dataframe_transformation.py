import pandas as pd

from datetime import datetime
from dateutil.relativedelta import relativedelta


"""
Functions to transform the raw data in dataframes in the same format as data from data.csv
into a datafame with the same format the model is trained on."""

# Minimum values of each column from cleaned_data.csv
COLUMNS_MIN = {'month': 0.0, 'flat_type': 1.0, 'storey_range': 2.0, 'floor_area_sqm': 31.0,
 'lease_commence_date': 1966.0, 'remaining_lease': 468.0, 'town_ANG MO KIO': 0.0, 'town_BEDOK': 0.0,
 'town_BISHAN': 0.0, 'town_BUKIT BATOK': 0.0, 'town_BUKIT MERAH': 0.0, 'town_BUKIT PANJANG': 0.0,
 'town_BUKIT TIMAH': 0.0, 'town_CENTRAL AREA': 0.0, 'town_CHOA CHU KANG': 0.0, 'town_CLEMENTI': 0.0,
 'town_GEYLANG': 0.0, 'town_HOUGANG': 0.0, 'town_JURONG EAST': 0.0, 'town_JURONG WEST': 0.0,
 'town_KALLANG/WHAMPOA': 0.0, 'town_MARINE PARADE': 0.0, 'town_PASIR RIS': 0.0, 'town_PUNGGOL': 0.0,
 'town_QUEENSTOWN': 0.0, 'town_SEMBAWANG': 0.0, 'town_SENGKANG': 0.0, 'town_SERANGOON': 0.0,
 'town_TAMPINES': 0.0, 'town_TOA PAYOH': 0.0, 'town_WOODLANDS': 0.0, 'town_YISHUN': 0.0,
 'flat_model_2-room': 0.0, 'flat_model_3Gen': 0.0, 'flat_model_Adjoined flat': 0.0, 'flat_model_Apartment': 0.0,
 'flat_model_DBSS': 0.0, 'flat_model_Improved': 0.0, 'flat_model_Improved-Maisonette': 0.0, 'flat_model_Maisonette': 0.0, 
 'flat_model_Model A': 0.0, 'flat_model_Model A-Maisonette': 0.0, 'flat_model_Model A2': 0.0, 'flat_model_Multi Generation': 0.0,
 'flat_model_New Generation': 0.0, 'flat_model_Premium Apartment': 0.0, 'flat_model_Premium Apartment Loft': 0.0, 'flat_model_Premium Maisonette': 0.0,
 'flat_model_Simplified': 0.0, 'flat_model_Standard': 0.0, 'flat_model_Terrace': 0.0, 'flat_model_Type S1': 0.0,
 'flat_model_Type S2': 0.0}

# Maximum values of each column from cleaned_data.csv
COLUMNS_MAX = {'month': 119.0, 'flat_type': 7.0, 'storey_range': 50.0, 'floor_area_sqm': 366.7,
 'lease_commence_date': 2023.0, 'remaining_lease': 1173.0, 'town_ANG MO KIO': 1.0, 'town_BEDOK': 1.0,
 'town_BISHAN': 1.0, 'town_BUKIT BATOK': 1.0, 'town_BUKIT MERAH': 1.0, 'town_BUKIT PANJANG': 1.0,
 'town_BUKIT TIMAH': 1.0, 'town_CENTRAL AREA': 1.0, 'town_CHOA CHU KANG': 1.0, 'town_CLEMENTI': 1.0,
 'town_GEYLANG': 1.0, 'town_HOUGANG': 1.0, 'town_JURONG EAST': 1.0, 'town_JURONG WEST': 1.0, 'town_KALLANG/WHAMPOA': 1.0,
 'town_MARINE PARADE': 1.0, 'town_PASIR RIS': 1.0, 'town_PUNGGOL': 1.0, 'town_QUEENSTOWN': 1.0,
 'town_SEMBAWANG': 1.0, 'town_SENGKANG': 1.0, 'town_SERANGOON': 1.0, 'town_TAMPINES': 1.0,
 'town_TOA PAYOH': 1.0, 'town_WOODLANDS': 1.0, 'town_YISHUN': 1.0, 'flat_model_2-room': 1.0,
 'flat_model_3Gen': 1.0, 'flat_model_Adjoined flat': 1.0, 'flat_model_Apartment': 1.0, 'flat_model_DBSS': 1.0, 
 'flat_model_Improved': 1.0, 'flat_model_Improved-Maisonette': 1.0, 'flat_model_Maisonette': 1.0, 'flat_model_Model A': 1.0,
 'flat_model_Model A-Maisonette': 1.0, 'flat_model_Model A2': 1.0, 'flat_model_Multi Generation': 1.0, 'flat_model_New Generation': 1.0,
 'flat_model_Premium Apartment': 1.0, 'flat_model_Premium Apartment Loft': 1.0,
 'flat_model_Premium Maisonette': 1.0, 'flat_model_Simplified': 1.0, 'flat_model_Standard': 1.0, 'flat_model_Terrace': 1.0,
 'flat_model_Type S1': 1.0, 'flat_model_Type S2': 1.0}


def date_to_number(date):
    base_date = datetime.strptime('2017-01', '%Y-%m')
    formatted_date = datetime.strptime(date, '%Y-%m')
    time_delta = relativedelta(formatted_date, base_date)
    return time_delta.years * 12 + time_delta.months


def convert_month(df):
    df['month'] = df['month'].apply(lambda x: date_to_number(x))
    return df


def convert_flat_type(df):
    df['flat_type'] = df['flat_type'].apply(lambda x: int(x[0]) 
                                            if x[0].isdigit() == True 
                                            else(6 if x == 'MULTI-GENERATION' 
                                            else 7)) 

    return df


def lease_to_number(date):
    formatted_date = date.split(' ')
    result = None
    try:
        result = int(formatted_date[0]) * 12 + int(formatted_date[2])
        return result

    except IndexError:
        result = int(formatted_date[0]) * 12
        return result


def convert_lease(df):
    df['remaining_lease'] = df['remaining_lease'].apply(lambda x: lease_to_number(x))   
    return df


def storey_to_number(storey):
    # Takes middle value of the storey range
    result = (int(storey[0:2]) + int(storey[6:8])) / 2
    return result


def convert_storey(df):
    df['storey_range'] = df['storey_range'].apply(lambda x: storey_to_number(x))
    return df


def convert_df(df):
    df_encoded = convert_storey(convert_lease(convert_flat_type(convert_month(df))))

    columns = list(df_encoded.columns)
    columns_min = pd.Series(COLUMNS_MIN)
    columns_max = pd.Series(COLUMNS_MAX)
    df_scaled = (df_encoded[columns] - columns_min) / (columns_max - columns_min)
    df_scaled = df_scaled.astype(float)

    return df_scaled


def extract_year(date):
    if date[0] == '0':
        year = date[1]
        return int(year)

    else:
        year = date[0:2]
        return int(year)



