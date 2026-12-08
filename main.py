import streamlit as st

st.set_page_config(
    page_title = 'HDP Resale Price Predictor',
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

st.title("What's my HDB worth?")

with st.container(border = True, width = 'stretch'):
    with st.form('Estimate flat price', border = False):
        flat_type = st.pills('Flat type', FLAT_TYPES, selection_mode = 'single')

        col1, col2, col3, col4 = st.columns([1,1,1,1], width = 'stretch')

        with col1:
            town = st.selectbox(label = 'Town', options = TOWNS, key = 'town')

        with col2:
            floor_area = st.text_input(label = 'Floor area (sqm)', key = 'floor_area')

        with col3:
            storey = st.selectbox(label = 'Storey', options = STOREY_RANGE, key = 'storey')

        with col4:
            lease_commence_date = st.selectbox(label = 'Lease commnce date', options = LEASE_COMMENCE_DATES, 
                                               key = 'lease_commence_date')

        estimate_price = st.form_submit_button(label = 'Estimate price', key = 'estimate_price')





        