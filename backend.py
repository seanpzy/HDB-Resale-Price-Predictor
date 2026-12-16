import pandas as pd
import torch

from datetime import datetime
from dateutil.relativedelta import relativedelta
from dataframe_transformation import convert_df, extract_year
from models.model import PricePredictorV1

columns = ['month', 'flat_type', 'storey_range', 'floor_area_sqm',
 'lease_commence_date', 'remaining_lease', 'town_ANG MO KIO', 'town_BEDOK',
 'town_BISHAN', 'town_BUKIT BATOK', 'town_BUKIT MERAH', 'town_BUKIT PANJANG',
 'town_BUKIT TIMAH', 'town_CENTRAL AREA', 'town_CHOA CHU KANG', 'town_CLEMENTI',
 'town_GEYLANG', 'town_HOUGANG', 'town_JURONG EAST', 'town_JURONG WEST',
 'town_KALLANG/WHAMPOA', 'town_MARINE PARADE', 'town_PASIR RIS', 'town_PUNGGOL',
 'town_QUEENSTOWN', 'town_SEMBAWANG', 'town_SENGKANG', 'town_SERANGOON',
 'town_TAMPINES', 'town_TOA PAYOH', 'town_WOODLANDS', 'town_YISHUN', 'flat_model_2-room', 
 'flat_model_3Gen', 'flat_model_Adjoined flat', 'flat_model_Apartment', 'flat_model_DBSS', 
 'flat_model_Improved', 'flat_model_Improved-Maisonette', 'flat_model_Maisonette', 'flat_model_Model A',
 'flat_model_Model A-Maisonette', 'flat_model_Model A2', 'flat_model_Multi Generation', 'flat_model_New Generation',
 'flat_model_Premium Apartment', 'flat_model_Premium Apartment Loft', 'flat_model_Premium Maisonette', 'flat_model_Simplified',
 'flat_model_Standard', 'flat_model_Terrace', 'flat_model_Type S1', 'flat_model_Type S2']

CURRENT_YEAR = datetime.now().strftime('%Y')


predictor_model = PricePredictorV1().to('cpu')
predictor_model.load_state_dict(torch.load(f = 'models/model_V3.pth', map_location = torch.device('cpu')))


full_data_df = pd.read_csv('data.csv')


def process_df(flat_type, flat_model, town, floor_area, storey, lease_commence_date, 
               remaining_lease_years, remaining_lease_months):
    df  = pd.DataFrame([{col: 0 for col in columns}], dtype = object)
    
    town_column = f'town_{town}'
    flat_model_column = f'flat_model_{flat_model}'

    if len(str(remaining_lease_months)) == 1:
        remaining_lease_months = '0' + str(remaining_lease_months)

    remaining_lease = f'{remaining_lease_years} years {remaining_lease_months} months'
    month = datetime.now().strftime('%Y-%m')

    df.loc[0, 'month'] = month
    df.loc[0, 'flat_type'] = flat_type
    df.loc[0, flat_model_column] = 1
    df.loc[0, town_column] = 1
    df.loc[0, 'storey_range'] = storey
    df.loc[0, 'floor_area_sqm'] = floor_area
    df.loc[0, 'lease_commence_date'] = lease_commence_date
    df.loc[0, 'remaining_lease'] = remaining_lease

    df_converted = convert_df(df)
    features = torch.tensor(df_converted.to_numpy(), dtype = torch.float32)

    return features


def model_predict(features, model = predictor_model):
    model.eval()
    with torch.inference_mode():
        logit = model(features)
        prediction_label = int(logit * 1000000)
    return prediction_label


def predict_price(flat_type, flat_model, town, floor_area, storey, lease_commence_date, 
                  remaining_lease_years, remaining_lease_months):
    
    features = process_df(flat_type, flat_model, town, floor_area, storey, lease_commence_date, 
                          remaining_lease_years, remaining_lease_months)

    price = model_predict(features = features)
    return price


def most_recent_year(town, flat_type, flat_model, df = full_data_df):
    current_year = CURRENT_YEAR
    lowest_year = df['month'].min()[0:4] # Find the least recent year that the data contains

    while int(current_year) >= int(lowest_year):
        df_filtered = df.loc[(df['town'] == town) & (df['flat_type'] == flat_type) 
                                          & (df['flat_model'] == flat_model) 
                                          & (df['month'].str.contains(current_year)), 
                                          ['month', 'town', 'flat_type', 
                                           'flat_model', 'storey_range', 'remaining_lease', 'resale_price']]

        if df_filtered.empty and current_year == lowest_year:
            return (None, False)

        elif df_filtered.empty and current_year != lowest_year:
            current_year = str(int(current_year) - 1)

        else:
            return (df_filtered, current_year)
        
        
def price_trend(town, flat_type, flat_model, df = full_data_df):
    df_filtered = df.loc[(df['town'] == town) & (df['flat_type'] == flat_type) 
                                  & (df['flat_model'] == flat_model), 
                                  ['month', 'resale_price']]

    if df_filtered.empty:
        return (None, False)

    else:
        df_filtered['month'] = pd.to_datetime(df_filtered['month'])

        df_averaged = df_filtered.groupby(df_filtered['month'].dt.year)['resale_price'].mean().reset_index()
        lowest_year = df_averaged['month'].min()[0:4]

        return (df_averaged, lowest_year)


def price_by_storey(town, flat_type, flat_model):
    df, recent_data_date = most_recent_year(town = town, flat_type = flat_type, flat_model = flat_model)

    if recent_data_date:
        df_filtered = df[['storey_range', 'resale_price']]
        df_averaged = df_filtered.groupby(df_filtered['storey_range'])['resale_price'].mean().reset_index()

        return (df_averaged, recent_data_date)

    elif recent_data_date is False:
        return (None, False)


def compare_estimates(town, flat_type, flat_model):
    df, recent_data_date = most_recent_year(town = town, flat_type = flat_type, flat_model = flat_model)

    if recent_data_date:
        df_filtered = df[['resale_price']]
        bottom_quantile = df_filtered['resale_price'].quantile(0.1)
        top_quantile = df_filtered['resale_price'].quantile(0.9)
        num_of_sales = len(df_filtered)
        return (bottom_quantile, top_quantile, num_of_sales, recent_data_date)

    elif recent_data_date is False:
        return (None, None, None, False)
    


def compare_by_lease(town, flat_type, flat_model, df = full_data_df):
     
     df_filtered = df[['month', 'town', 'flat_type', 'flat_model', 'remaining_lease', 'resale_price']].copy()

     df_filtered['remaining_lease'] = df_filtered['remaining_lease'].apply(lambda x: extract_year(x))

     df_filtered = df_filtered.loc[(df_filtered['town'] == town) & (df_filtered['flat_type'] == flat_type) 
                                          & (df_filtered['flat_model'] == flat_model) & (df['month'].str.contains(CURRENT_YEAR)), 
                                          ['remaining_lease', 'resale_price']]
     
     
     labels = ['1-10', '11-20', '21-30', '31-40', '41-50', '51-60', '61-70', '71-80', '81-90', '91-99']
     bins = [1, 10, 20, 30, 40, 50, 60, 70, 80, 90, 99]
     df_filtered['lease_group'] = pd.cut(df_filtered['remaining_lease'], bins = bins, labels = labels, include_lowest = True)

     df_grouped = df_filtered.groupby(df_filtered['lease_group'])['resale_price'].mean().reset_index()
     return df_grouped, CURRENT_YEAR



def recent_sales(town, flat_type, df = full_data_df):
    current_year = CURRENT_YEAR

    # Get the most 
    contains = False
    while contains == False:
        most_recent = full_data_df['month'].max()
        if current_year in most_recent:
            break


    # Select the month, town, flat_type, flat_model, storey_range and resale_price columns from
    # the data where the town and flat type matches the user's input.

    df_filtered = df[['month', 'town', 'flat_type', 'flat_model', 'storey_range', 'resale_price']]
    df_filtered = df_filtered.loc[(df_filtered['town'] == town) & (df_filtered['flat_type'] == flat_type) 
                                  & (df['month'].str.contains(current_year)), 
                                  ['month', 'flat_type', 'flat_model', 
                                   'storey_range', 'resale_price']].sort_values(by = 'month', ascending = False)

    # Check if there are no recorded sales of flats that match the user's town and flat type
    if df_filtered.empty:
        return None, False

    else:
        df_filtered['resale_price'] = df_filtered['resale_price'].apply(lambda x: f'${x:,.0f}')

        return df_filtered, True












    




