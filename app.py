
import streamlit as st
import pandas as pd
import sqlite3
import folium
import plotly.express as px
from streamlit_folium import st_folium

# 1. Dashboard configuration
st.set_page_config(
    page_title="Swiss Bicycle Parking Dashboard",
    page_icon="🚲",
    layout="wide"
)

st.title("🚲 Smart Bicycle Parking Dashboard")
st.caption("Switzerland | Interactive Parking Analytics")

# 2. Load database
@st.cache_data
def load_data():
    conn = sqlite3.connect("swiss_bicycle_parking.db")
    data = pd.read_sql_query(
        "SELECT * FROM bicycle_parking_facilities",
        conn
    )
    conn.close()
    return data

try:
    df = load_data()
except Exception as e:
    st.error(f"Database loading error: {e}")
    st.stop()

# 3. Prepare data
df["standard_capacity"] = pd.to_numeric(
    df["standard_capacity"], errors="coerce"
).fillna(0)

df["latitude"] = pd.to_numeric(df["latitude"], errors="coerce")
df["longitude"] = pd.to_numeric(df["longitude"], errors="coerce")

df = df.dropna(subset=["latitude", "longitude"])

# 4. Sidebar filters
st.sidebar.title("Dashboard Filters")

cities = ["All Cities"] + sorted(
    df["city"].dropna().unique().tolist()
)

selected_city = st.sidebar.selectbox(
    "Select City", cities
)

facility_types = ["All Types"] + sorted(
    df["parkingFacilityType"].dropna().unique().tolist()
)

selected_type = st.sidebar.selectbox(
    "Facility Type", facility_types
)

filtered_df = df.copy()

if selected_city != "All Cities":
    filtered_df = filtered_df[
        filtered_df["city"] == selected_city
    ]

if selected_type != "All Types":
    filtered_df = filtered_df[
        filtered_df["parkingFacilityType"] == selected_type
    ]

# 5. Summary metrics
st.subheader("Parking Overview")

col1, col2, col3 = st.columns(3)

col1.metric("Total Facilities", f"{len(filtered_df):,}")
col2.metric(
    "Total Capacity",
    f"{int(filtered_df['standard_capacity'].sum()):,}"
)
col3.metric("Cities Covered", filtered_df["city"].nunique())

st.divider()

# 6. City capacity chart
st.subheader("Top 10 Cities by Parking Capacity")

city_data = (
    filtered_df.groupby("city")["standard_capacity"]
    .sum()
    .nlargest(10)
    .reset_index()
)

fig1 = px.bar(
    city_data,
    x="city",
    y="standard_capacity",
    color="standard_capacity",
    title="Parking Capacity by City",
    labels={
        "city": "City",
        "standard_capacity": "Parking Capacity"
    }
)

st.plotly_chart(fig1, use_container_width=True)

# 7. Facility size distribution
st.subheader("Facility Size Distribution")

def get_category(capacity):
    if capacity <= 50:
        return "Small"
    elif capacity <= 200:
        return "Medium"
    elif capacity <= 500:
        return "Large"
    return "Very Large"

filtered_df["capacity_category"] = (
    filtered_df["standard_capacity"].apply(get_category)
)

category_data = (
    filtered_df["capacity_category"]
    .value_counts()
    .reset_index()
)

category_data.columns = ["Category", "Facilities"]

fig2 = px.pie(
    category_data,
    names="Category",
    values="Facilities",
    title="Bicycle Parking Facility Categories"
)

st.plotly_chart(fig2, use_container_width=True)

# 8. Interactive Switzerland map
st.subheader("Bicycle Parking Locations")

center = [46.8182, 8.2275]

parking_map = folium.Map(
    location=center,
    zoom_start=8 if selected_city == "All Cities" else 13,
    tiles=None
)

folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri",
    name="Esri World Street Map"
).add_to(parking_map)

for _, row in filtered_df.iterrows():

    capacity = row["standard_capacity"]

    if capacity <= 50:
        marker_color = "green"
    elif capacity <= 200:
        marker_color = "orange"
    else:
        marker_color = "red"

    popup = f"""
    <b>Facility:</b> {row.get('displayName', 'Unknown')}<br>
    <b>City:</b> {row.get('city', 'Unknown')}<br>
    <b>Capacity:</b> {capacity}
    """

    folium.Marker(
        location=[row["latitude"], row["longitude"]],
        popup=folium.Popup(popup, max_width=300),
        tooltip=str(row.get("displayName", "Bicycle Parking")),
        icon=folium.Icon(
            color=marker_color,
            icon="bicycle",
            prefix="fa"
        )
    ).add_to(parking_map)

st_folium(
    parking_map,
    height=550,
    use_container_width=True
)

# 9. Facility search and table
st.subheader("Facility Details")

search = st.text_input("Search facility by name")

table_df = filtered_df.copy()

if search:
    table_df = table_df[
        table_df["displayName"].astype(str)
        .str.contains(search, case=False, na=False)
    ]

columns = [
    "displayName",
    "city",
    "parkingFacilityType",
    "standard_capacity",
    "latitude",
    "longitude"
]

st.dataframe(
    table_df[columns],
    use_container_width=True,
    hide_index=True
)

# 10. Download data
csv = table_df.to_csv(index=False).encode("utf-8")

st.download_button(
    "Download Facility Data",
    data=csv,
    file_name="swiss_bicycle_parking.csv",
    mime="text/csv"
)

st.success("Dashboard loaded successfully!")

st.caption(
    "Source: Swiss OpenTransportData. "
    "Capacity represents recorded parking capacity, "
    "not live available spaces."
)
