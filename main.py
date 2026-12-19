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

        col_1, col_2, col_3, col_4 = st.columns([1,1,1,1], width = 'stretch')

        with col_1:
            town = st.selectbox(label = 'Town', options = TOWNS, key = 'town')

        with col_2:
            floor_area = st.number_input(label = 'Floor area (sqm)', min_value = 30, max_value = 270, 
                                         step = 1, format = '%d', key = 'floor_area')

        with col_3:
            storey = st.selectbox(label = 'Storey', options = STOREY_RANGE, key = 'storey')

        with col_4:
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
            col_5, col_6, col_7 = st.columns([1,1,1])

            with col_5:
                st.metric(label = 'Estimated resale price', value = f'${predicted_price:,}', delta = '± $69,000', 
                          delta_arrow = 'off', delta_color = 'red', border = True, width = 'stretch')

            with col_6:
                st.metric(label = 'Price per sqm', value = f'${(predicted_price / floor_area):,.2f}', 
                          delta = f'± ${69000 / floor_area:,.2f}', delta_arrow = 'off', delta_color = 'red', 
                          border = True, width = 'stretch')

            with col_7:
                st.metric(label = 'Remaining lease', value = f'{remaining_lease_years} years {remaining_lease_months} months', 
                        delta = f'Lease commenced: {lease_commence_date}', delta_arrow = 'off', delta_color = 'red',
                        border = True, width = 'stretch')


        col_8, col_9 = st.columns([1,1])
        with col_8:
            with st.container(border = True, width = 'stretch'):
                df, lowest_year = price_trend(town = town, flat_type = flat_type, flat_model = flat_model)

                if lowest_year is False:
                    st.subheader(f'No data available for {flat_type} {flat_model} flats in {town}')

                else:
                    fig = px.line(df, x = 'month', y = 'resale_price', labels = {'month' : 'Year', 'resale_price' : 'Resale Price'},
                                title = f'Price trend since {lowest_year} in {town} for {flat_type} {flat_model} flats', 
                                subtitle = 'Graph shows the yearly average value for your flat type and model in your town',
                                markers = True)

                    current_year = int(datetime.now().strftime('%Y'))
                        
                    fig_scatter = fig.add_scatter(x = [current_year], y = [predicted_price], mode = 'markers', 
                                    marker = dict(size = 10, color = 'red'), 
                                    name = f'Your estimated resale value: {predicted_price:,.0f}')

                    st.plotly_chart(fig)


        with col_9:
            with st.container(border = True, width = 'stretch'):
                bottom_quantile, top_quantile, num_of_sales, recent_data_date = compare_estimates(town = town, flat_type = flat_type, 
                                                                                     flat_model = flat_model)

                if recent_data_date is False:
                    st.subheader(f'No data available for {flat_type} {flat_model} flats in {town}')
                    

                elif bottom_quantile == top_quantile:
                    fig = px.scatter(title = 'Where your estimate sits', 
                                     subtitle = f'Based on {num_of_sales} sales of {flat_type} {flat_model} flats in {town} from {recent_data_date}',
                                     x = [bottom_quantile], y = [0],
                                     labels = {'x' : 'Resale price', 'y' : ''})

                else:
                    fig = px.line(title = 'Where your estimate sits', 
                                subtitle = f'Based on {num_of_sales} sales of {flat_type} {flat_model} flats in {town} from {recent_data_date}', 
                                x = [bottom_quantile, top_quantile], y = [0, 0], 
                                labels = {'x' : 'Resale price', 'y' : ''}, markers = True)

                    fig.update_traces(line_width = 20)
                    fig.update_yaxes(visible = False)

                    fig.add_annotation(x = bottom_quantile, y = 0, text = f'Low end (10th percentile): ${bottom_quantile:,.0f}', 
                                       showarrow = False, yshift = 25, font = dict(size = 12, color = 'white'))
                    
                    fig.add_annotation(x = top_quantile, y = 0, text = f'High End: ${top_quantile:,.0f}', 
                                       showarrow = False, yshift = 25, font = dict(size = 12, color = 'white'))
                    
                    fig.add_scatter(x = [predicted_price], y = [0], mode = 'markers', 
                                    marker = dict(size = 13, color = 'red'), name = f'Your estimated resale value: ${predicted_price:,.0f}')

                    st.plotly_chart(fig)
            

        col_10, col_11 = st.columns([1,1])

        with col_10:
            with st.container(border = True, width = 'stretch'):
                    df, recent_data_date = price_by_storey(town = town, flat_type = flat_type, flat_model = flat_model)

                    if recent_data_date is False:
                        st.subheader(f'No data available for {flat_type} {flat_model} flats in {town}')

                    else:
                        fig = px.bar(df, title = f'Average price by storey range for similar flats sold in {recent_data_date}', 
                                     x = 'resale_price', y = 'storey_range', 
                                    labels = {'resale_price' : 'Resale Price ($)', 'storey_range' : 'Storey Range'}, 
                                    orientation = 'h')
                        
                        st.plotly_chart(fig)

        with col_11:
            with st.container(border = True, width = 'stretch'):
                df, recent_data_date = compare_by_lease(town = town, flat_type = flat_type, flat_model = flat_model)

                if recent_data_date is False:
                    st.subheader(f'No data available for {flat_type} {flat_model} flats in {town}')

                else:
                    fig = px.line(df, x = 'lease_group', y = 'resale_price', 
                                  title = f'Average resale value of similar flats in {recent_data_date} based on remaining lease',
                                  subtitle = f'Most recent year with sales that match your flat type: {recent_data_date}',
                                  labels = {'lease_group' : 'Remaining lease (years)', 'resale_price' : 'Resale Price ($)'}, markers = True)

                    st.plotly_chart(fig)   

        with st.container(border = True, width = 'stretch'):
            df, recent_data_date = recent_sales(town = town, flat_type = flat_type, flat_model = flat_model)

            if recent_data_date is False:
                st.subheader(f'No recorded sales of {flat_type} {flat_model} flats in {town}')

            else:
                st.subheader(f'Recent similar sales in {recent_data_date}')
                st.caption(f'{len(df)} sales of {flat_type} flats in {town}')
                st.dataframe(df, hide_index = True)

        col_12, col_13 = st.columns([1,1])

        with col_12:
            with st.container(border = True, width = 'stretch'):
                st.subheader('How accurate is this model?')
                st.write("""The model was trained on approximately 200,000 real resale HDB data ranging from 2017-2024
                            and was tested on resale data from ranging from 2025-2026. During testing, the model was off by an average of 
                            $69,000.
                            The data used in this project was sourced openly from data.gov.sg 
                            from the following link: https://data.gov.sg/datasets/d_8b84c4ee58e3cfc0ece0d773c8ca6abc/view""")

        with col_13:
            with st.container(border = True, width = 'stretch'):
                st.subheader('Disclaimer:')
                st.write("""The predicted price should be treated as an estimate and not a legitimate valuation.
                            The model was trained with generalised information about resale flats such as Flat Type,
                            Flat Model, Date of Sale, Town which the flat is located, Storey, Floor Area and Remaining Lease Left.
                            It cannot take into account other critical factors such as the state of the economy, proximity to MRT stations,
                            proximity to schools, renovation works and other amenities which are specific to your flat's exact location.
                            """)

            