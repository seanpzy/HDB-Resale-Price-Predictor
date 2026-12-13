import pandas as pd
import torch

from datetime import datetime
from dateutil.relativedelta import relativedelta
from dataframe_transformation import convert_df
from models.model import PricePredictorV0

columns = ['month', 'flat_type', 'storey_range',
 'floor_area_sqm',
 'lease_commence_date',
 'remaining_lease',
 'town_ANG MO KIO',
 'town_BEDOK',
 'town_BISHAN',
 'town_BUKIT BATOK',
 'town_BUKIT MERAH',
 'town_BUKIT PANJANG',
 'town_BUKIT TIMAH',
 'town_CENTRAL AREA',
 'town_CHOA CHU KANG',
 'town_CLEMENTI',
 'town_GEYLANG',
 'town_HOUGANG',
 'town_JURONG EAST',
 'town_JURONG WEST',
 'town_KALLANG/WHAMPOA',
 'town_MARINE PARADE',
 'town_PASIR RIS',
 'town_PUNGGOL',
 'town_QUEENSTOWN',
 'town_SEMBAWANG',
 'town_SENGKANG',
 'town_SERANGOON',
 'town_TAMPINES',
 'town_TOA PAYOH',
 'town_WOODLANDS',
 'town_YISHUN',
 'flat_model_2-room',
 'flat_model_3Gen',
 'flat_model_Adjoined flat',
 'flat_model_Apartment',
 'flat_model_DBSS',
 'flat_model_Improved',
 'flat_model_Improved-Maisonette',
 'flat_model_Maisonette',
 'flat_model_Model A',
 'flat_model_Model A-Maisonette',
 'flat_model_Model A2',
 'flat_model_Multi Generation',
 'flat_model_New Generation',
 'flat_model_Premium Apartment',
 'flat_model_Premium Apartment Loft',
 'flat_model_Premium Maisonette',
 'flat_model_Simplified',
 'flat_model_Standard',
 'flat_model_Terrace',
 'flat_model_Type S1',
 'flat_model_Type S2']


device = 'cuda' if torch.cuda.is_available() else 'cpu'
predictor_model = PricePredictorV0().to(device)
predictor_model.load_state_dict(torch.load(f = 'models/model_V2.pth'))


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
        logit = model(features.to(device))
        prediction_label = int(logit * 1000000)
    return prediction_label


def predict_price(flat_type, flat_model, town, floor_area, storey, lease_commence_date, 
                  remaining_lease_years, remaining_lease_months):
    
    features = process_df(flat_type, flat_model, town, floor_area, storey, lease_commence_date, 
                          remaining_lease_years, remaining_lease_months)

    price = model_predict(features = features)
    return price


def price_trend(town, flat_type, flat_model, df = full_data_df):
    df_filtered = df[['month', 'town', 'flat_type', 'flat_model', 'resale_price']].copy()
    df_filtered = df_filtered.loc[(df_filtered['town'] == town) & (df_filtered['flat_type'] == flat_type) 
                                  & (df_filtered['flat_model'] == flat_model), 
                                  ['month', 'resale_price']]

    df_filtered['month'] = pd.to_datetime(df_filtered['month'])

    df_averaged = df_filtered.groupby(df_filtered['month'].dt.year)['resale_price'].mean().reset_index()

    return df_averaged

def price_by_storey(town, flat_type, flat_model, df = full_data_df):
    df_filtered = df[['town', 'flat_type', 'flat_model', 'storey_range', 'resale_price']].copy()
    df_filtered = df_filtered.loc[(df_filtered['town'] == town) & (df_filtered['flat_type'] == flat_type) 
                                  & (df_filtered['flat_model'] == flat_model), 
                                  ['storey_range', 'resale_price']]


    df_averaged = df_filtered.groupby(df_filtered['storey_range'])['resale_price'].mean().reset_index()

    return df_averaged


def compare_estimates(town, flat_type, flat_model, df = full_data_df):
    df_filtered = df[['town', 'flat_type', 'flat_model', 'storey_range', 'resale_price']].copy()
    df_filtered = df_filtered.loc[(df_filtered['town'] == town) & (df_filtered['flat_type'] == flat_type) 
                                      & (df_filtered['flat_model'] == flat_model), 
                                      ['resale_price']]

    minimum = df_filtered['resale_price'].min()
    maximum = df_filtered['resale_price'].max()
    num_of_sales = len(df_filtered)
    return minimum, maximum, num_of_sales







    




