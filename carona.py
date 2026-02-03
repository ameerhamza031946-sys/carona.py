import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px

# Load the CSV data
@st.cache_data
def load_data():
    df = pd.read_csv('crowd-sourced-covid-19-testing-locations.csv')
    return df

df = load_data()

# Title
st.title('COVID-19 Testing Locations Dashboard')

# Sidebar filters
st.sidebar.header('Filters')

# State filter
states = sorted(df['location_address_region'].dropna().unique())
selected_state = st.sidebar.multiselect('Select State(s)', states, default=states[:5] if len(states) > 5 else states)

# Verification status filter
verification_options = df['is_verified'].dropna().unique()
selected_verification = st.sidebar.multiselect('Verification Status', verification_options, default=verification_options)

# Service type filter
service_types = df['location_place_of_service_type'].dropna().unique()
selected_service = st.sidebar.multiselect('Service Type', service_types, default=service_types)

# Filter data
filtered_df = df.copy()
if selected_state:
    filtered_df = filtered_df[filtered_df['location_address_region'].isin(selected_state)]
if selected_verification:
    filtered_df = filtered_df[filtered_df['is_verified'].isin(selected_verification)]
if selected_service:
    filtered_df = filtered_df[filtered_df['location_place_of_service_type'].isin(selected_service)]

# Key statistics
st.header('Key Statistics')
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric('Total Locations', len(filtered_df))
with col2:
    verified_count = len(filtered_df[filtered_df['is_verified'] == 't'])
    st.metric('Verified Locations', verified_count)
with col3:
    unique_states = filtered_df['location_address_region'].nunique()
    st.metric('States Covered', unique_states)
with col4:
    service_count = filtered_df['location_place_of_service_type'].nunique()
    st.metric('Service Types', service_count)

# Map
st.header('Locations Map')
if not filtered_df.empty:
    # Create a map centered on the US
    m = folium.Map(location=[39.8283, -98.5795], zoom_start=4)

    # Add markers
    for idx, row in filtered_df.iterrows():
        if pd.notna(row['lat']) and pd.notna(row['lng']):
            popup_text = f"<b>{row['location_name']}</b><br>{row['location_address_street']}<br>{row['location_address_locality']}, {row['location_address_region']}<br>Verified: {row['is_verified']}<br>Type: {row['location_place_of_service_type']}"
            folium.Marker(
                location=[row['lat'], row['lng']],
                popup=popup_text,
                icon=folium.Icon(color='red' if row['is_verified'] == 't' else 'blue')
            ).add_to(m)

    # Display the map
    st_folium(m)
else:
    st.write('No locations match the selected filters.')

# Data table
st.header('Locations Table')
st.dataframe(filtered_df[['location_name', 'location_address_street', 'location_address_locality', 'location_address_region', 'is_verified', 'location_place_of_service_type', 'location_contact_phone_main']].reset_index(drop=True))

# Charts
st.header('Visualizations')

# Service type distribution
if not filtered_df.empty:
    service_counts = filtered_df['location_place_of_service_type'].value_counts()
    fig = px.bar(service_counts, x=service_counts.index, y=service_counts.values, title='Service Types Distribution')
    st.plotly_chart(fig)

    # Verification status
    verification_counts = filtered_df['is_verified'].value_counts()
    fig2 = px.pie(verification_counts, names=verification_counts.index, values=verification_counts.values, title='Verification Status')
    st.plotly_chart(fig2)
