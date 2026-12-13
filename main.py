import streamlit as st
import plotly.express as px

from datetime import datetime
from backend import predict_price, price_trend, price_by_storey, compare_estimates

st.set_page_config(
    page_title = 'HDB Resale Price Predictor',
    layout = 'wide'
)

FLAT_TYPES = ['1 ROOM', '2 ROOM', '3 ROOM', 
              '4 ROOM', '5 ROOM', 'EXECUTIVE']

TOWNS = ['ANG MO KIO', 'BEDOK', 'BISHAN', 'BUKIT BATOK','BUKIT MERAH', 
         'BUKIT PANJANG', 'BUKIT TIMAH', 'CENTRAL AREA', 'CHOA CHU KANG', 
         'CLEMENTI', 'GEYLANG', 'HOUGANG', 'JURONG EAST', 'JURONG WEST', 
         'KALLANG/WHAMPOA', 'MARINE PARADE', 'PASIR RIS', 'PUNGGOL', 
         'QUEENSTOWN', 'SEMBAWANG', 'SENGKANG', 'SERANGOON', 'TAMPINES',
         'TOA PAYOH', 'WOODLANDS', 'YISHUN']

STOREY_RANGE = ['01 TO 03', '04 TO 06', '07 TO 09', '10 TO 12', '13 TO 15',
                '16 TO 18', '19 TO 21', '22 TO 24', '25 TO 27',
                '28 TO 30', '31 TO 33', '34 TO 36', '37 TO 39',
                '40 TO 42', '43 TO 45', '46 TO 48', '49 TO 51']

LEASE_COMMENCE_DATES = [i for i in range(1966, 2024 , 1)]

FLAT_MODELS = ['Improved', 'New Generation', 'DBSS', 'Standard',
 'Apartment', 'Simplified', 'Model A', 'Premium Apartment',
 'Adjoined flat', 'Model A-Maisonette', 'Maisonette', 'Type S1', 
 'Type S2', 'Model A2', 'Terrace', 'Improved-Maisonette',
 'Premium Maisonette', 'Multi Generation', 'Premium Apartment Loft', '2-room',
 '3Gen']


st.title("What's my HDB worth?")

# Section for user to input flat type
with st.container(border = True, width = 'stretch'):
    with st.form('Estimate flat price', border = False):
        flat_type = st.pills('Flat type', FLAT_TYPES, selection_mode = 'single')
        flat_model = st.selectbox(label = 'Flat Model', options = FLAT_MODELS, width = 475, key = 'flat_model')

        col1, col2, col3, col4, col5, col6 = st.columns([1,1,1,1,1,1], width = 'stretch')

        with col1:
            town = st.selectbox(label = 'Town', options = TOWNS, key = 'town')

        with col2:
            floor_area = st.number_input(label = 'Floor area (sqm)', min_value = 20, step = 1, format = '%d', key = 'floor_area')

        with col3:
            storey = st.selectbox(label = 'Storey', options = STOREY_RANGE, key = 'storey')

        with col4:
            lease_commence_date = st.selectbox(label = 'Lease commnce date', options = LEASE_COMMENCE_DATES, 
                                               key = 'lease_commence_date')

        with col5:
            remaining_lease_years = st.number_input(label = 'Remaining Lease (years)', min_value = 1, step = 1, format = '%d', key = 'remaining_lease_years')
            

        with col6:
            remaining_lease_months = st.number_input(label = 'Remaining Lease (months)', min_value = 0, step = 1, format = '%d', key = 'remaining_lease_months')
            

        estimate_price = st.form_submit_button(label = 'Estimate price', key = 'estimate_price')


# Section to display estimated resale price data
if estimate_price:
    with st.spinner('Estimating resale value...'):
        predicted_price = predict_price(flat_type = flat_type, flat_model = flat_model, town = town,
                                        floor_area = floor_area, storey = storey, lease_commence_date = lease_commence_date,
                                        remaining_lease_years = remaining_lease_years, remaining_lease_months = remaining_lease_months)
    

    with st.container(border = True, width = 'stretch'):
        col7, col8, col9 = st.columns([1,1,1])

        with col7:
            st.metric(label = 'Estimated resale price', value = f'${predicted_price:,}', width = 'stretch')

        with col8:
            st.metric(label = 'Price per sqm', value = f'${(predicted_price / floor_area):,.2f}', width = 'stretch')

        with col9:
            st.metric(label = 'Remaining lease', value = f'{remaining_lease_years} years {remaining_lease_months} months', width = 'stretch')


    col10, col11 = st.columns([1,1])
    with col10:
        with st.container(border = True, width = 'stretch'):
            df = price_trend(town = town, flat_type = flat_type, flat_model = flat_model)

            fig = px.line(df, x = 'month', y = 'resale_price', labels = {'month' : 'Year', 'resale_price' : 'Resale Price'},
                        title = f'Price trend in {town} for {flat_type} {flat_model} flats', 
                        subtitle = 'Graph shows the yearly average value for your flat type and model in your town',
                        markers = True)

            current_year = int(datetime.now().strftime('%Y'))
                
            fig_scatter = fig.add_scatter(x = [current_year], y = [predicted_price], mode = 'markers', 
                            marker = dict(size = 10, color = 'red'), 
                            name = 'Your estimated resale price')

            st.plotly_chart(fig)


    with col11:
        with st.container(border = True, width = 'stretch'):
            minimum, maximum, num_of_sales = compare_estimates(town = town, flat_type = flat_type, flat_model = flat_model)

            fig = px.line(title = 'Where your estimate sits', 
                          subtitle = f'Based on {num_of_sales} sales of {flat_type} {flat_model} flats in {town}', 
                          x = [minimum, maximum], y = [0, 0], 
                          labels = {'x' : 'Resale price', 'y' : ''}, markers = True)

            fig.update_traces(line_width = 20)
            fig.update_yaxes(visible = False)

            fig.add_annotation(x = minimum, y = 0, text = f'Low end: ${minimum:,.0f}', showarrow = False, yshift = 25, 
                               font = dict(size = 14, color = 'white'))
            
            fig.add_annotation(x = maximum, y = 0, text = f'High End: ${maximum:,.0f}', showarrow = False, yshift = 25, 
                               font = dict(size = 14, color = 'white'))
            
            fig.add_scatter(x = [predicted_price], y = [0], mode = 'markers', 
                            marker = dict(size = 13, color = 'red'), name = f'Your estimated price: ${predicted_price:,.0f}')

            st.plotly_chart(fig)
        

    col12, col13 = st.columns([1,1])

    with col12:
        with st.container(border = True, width = 'stretch'):
                df = price_by_storey(town = town, flat_type = flat_type, flat_model = flat_model)
    
                fig = px.bar(df, x = 'resale_price', y = 'storey_range', 
                             labels = {'resale_price' : 'Resale Price', 'storey_range' : 'Storey Range'}, 
                             orientation = 'h')
                
                st.plotly_chart(fig)




st.session_state
        