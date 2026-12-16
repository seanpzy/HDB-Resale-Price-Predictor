import streamlit as st
import plotly.express as px

from datetime import datetime
from dateutil.relativedelta import relativedelta
from backend import predict_price, price_trend, price_by_storey, compare_estimates, compare_by_lease, recent_sales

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


def calc_reamining_lease():
    current_date = datetime.now().strftime('%Y-%m')
    current_date = datetime.strptime(current_date, '%Y-%m')
    lease_end = datetime.strptime(str((lease_commence_date + 99)), '%Y')

    remaining_lease_years = relativedelta(lease_end, current_date).years
    remaining_lease_months = relativedelta(lease_end, current_date).months

    return remaining_lease_years, remaining_lease_months



st.title("What's my HDB worth?")

# Section for user to input flat type
with st.container(border = True, width = 'stretch'):
    with st.form('Estimate flat price', border = False):

        flat_type = st.pills('Flat type', FLAT_TYPES, selection_mode = 'single', default = '1 ROOM')
        flat_model = st.selectbox(label = 'Flat Model', options = FLAT_MODELS, width = 475, key = 'flat_model')

        col1, col2, col3, col4, col5, col6 = st.columns([1,1,1,1,1,1], width = 'stretch')

        with col1:
            town = st.selectbox(label = 'Town', options = TOWNS, key = 'town')

        with col2:
            floor_area = st.number_input(label = 'Floor area (sqm)', min_value = 30, max_value = 270, 
                                         step = 1, format = '%d', key = 'floor_area')

        with col3:
            storey = st.selectbox(label = 'Storey', options = STOREY_RANGE, key = 'storey')

        with col4:
            lease_commence_date = st.selectbox(label = 'Lease commnce date', options = LEASE_COMMENCE_DATES, 
                                               key = 'lease_commence_date')
            

        estimate_price = st.form_submit_button(label = 'Estimate price', key = 'estimate_price')


# Section to display estimated resale price data
if estimate_price:

    if flat_type == None:
     st.warning('Please fill in all required fields.')

    else:
        with st.spinner('Estimating resale value...'):
            remaining_lease_years, remaining_lease_months = calc_reamining_lease()

            predicted_price = predict_price(flat_type = flat_type, flat_model = flat_model, town = town,
                                            floor_area = floor_area, storey = storey, lease_commence_date = lease_commence_date,
                                            remaining_lease_years = remaining_lease_years, remaining_lease_months = remaining_lease_months)
        

        with st.container(border = True, width = 'stretch'):
            col7, col8, col9 = st.columns([1,1,1])

            with col7:
                st.metric(label = 'Estimated resale price', value = f'${predicted_price:,}', border = True, width = 'stretch')

            with col8:
                st.metric(label = 'Price per sqm', value = f'${(predicted_price / floor_area):,.2f}', border = True, width = 'stretch')

            with col9:
                st.metric(label = 'Remaining lease', value = f'{remaining_lease_years} years {remaining_lease_months} months', 
                        border = True, width = 'stretch')


        col10, col11 = st.columns([1,1])
        with col10:
            with st.container(border = True, width = 'stretch'):
                df, data_available = price_trend(town = town, flat_type = flat_type, flat_model = flat_model)

                if data_available is False:
                    st.subheader(f'No data available for {flat_type} {flat_model} flats in {town}')

                else:
                    fig = px.line(df, x = 'month', y = 'resale_price', labels = {'month' : 'Year', 'resale_price' : 'Resale Price'},
                                title = f'Price trend since 2017 in {town} for {flat_type} {flat_model} flats', 
                                subtitle = 'Graph shows the yearly average value for your flat type and model in your town',
                                markers = True)

                    current_year = int(datetime.now().strftime('%Y'))
                        
                    fig_scatter = fig.add_scatter(x = [current_year], y = [predicted_price], mode = 'markers', 
                                    marker = dict(size = 10, color = 'red'), 
                                    name = f'Your estimated resale value: {predicted_price:,.0f}')

                    st.plotly_chart(fig)


        with col11:
            with st.container(border = True, width = 'stretch'):
                minimum, maximum, num_of_sales = compare_estimates(town = town, flat_type = flat_type, flat_model = flat_model)

                fig = px.line(title = 'Where your estimate sits', 
                            subtitle = f'Based on {num_of_sales} sales of {flat_type} {flat_model} flats in {town} from 2017 onwards', 
                            x = [minimum, maximum], y = [0, 0], 
                            labels = {'x' : 'Resale price', 'y' : ''}, markers = True)

                fig.update_traces(line_width = 20)
                fig.update_yaxes(visible = False)

                fig.add_annotation(x = minimum, y = 0, text = f'Low end: ${minimum:,.0f}', showarrow = False, yshift = 25, 
                                font = dict(size = 14, color = 'white'))
                
                fig.add_annotation(x = maximum, y = 0, text = f'High End: ${maximum:,.0f}', showarrow = False, yshift = 25, 
                                font = dict(size = 14, color = 'white'))
                
                fig.add_scatter(x = [predicted_price], y = [0], mode = 'markers', 
                                marker = dict(size = 13, color = 'red'), name = f'Your estimated resale value: ${predicted_price:,.0f}')

                st.plotly_chart(fig)
            

        col12, col13 = st.columns([1,1])

        with col12:
            with st.container(border = True, width = 'stretch'):
                    df, recent_date_data = price_by_storey(town = town, flat_type = flat_type, flat_model = flat_model)

                    if recent_date_data is False:
                        st.subheader(f'No data available for {flat_type} {flat_model} flats in {town}')

                    else:
                        fig = px.bar(df, title = 'Average price by storey range for similar flats sold', x = 'resale_price', y = 'storey_range', 
                                    labels = {'resale_price' : 'Resale Price ($)', 'storey_range' : 'Storey Range'}, orientation = 'h')
                        
                        st.plotly_chart(fig)

        with col13:
            with st.container(border = True, width = 'stretch'):
                df, current_year = compare_by_lease(town = town, flat_type = flat_type, flat_model = flat_model)

                fig = px.line(df, x = 'lease_group', y = 'resale_price', title = f'Average resale value in {current_year} based on remaining lease',
                            labels = {'lease_group' : 'Remaining lease (years)', 'resale_price' : 'Resale Price ($)'}, markers = True)

                st.plotly_chart(fig)

        with st.container(border = True, width = 'stretch'):
            df, available = recent_sales(town = town, flat_type = flat_type)

            if available == False:
                st.subheader(f'No recorded sales of {flat_type} {flat_model} flats in {town}')

            else:
                st.subheader(f'Recent similar sales in {current_year}')
                st.caption(f'{len(df)} sales of {flat_type} flats in {town}')
                st.dataframe(df, hide_index = True)

            