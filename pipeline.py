
import os
import json
import sqlite3
import requests
import pandas as pd
from datetime import datetime, timezone

# --------------------------------------------------
# 1. API CONFIGURATION
# --------------------------------------------------

API_KEY = os.environ.get("SWISS_CKAN_API_KEY")

if not API_KEY:
    raise ValueError("Missing SWISS_CKAN_API_KEY environment variable")

METADATA_URL = "https://api.opentransportdata.swiss/ckan-api/package_show"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "User-Agent": "SmartBicycleParkingProject/1.0"
}

# --------------------------------------------------
# 2. FETCH LATEST DATASET METADATA
# --------------------------------------------------

response = requests.get(
    METADATA_URL,
    headers=headers,
    params={"id": "bike-and-car-parking"},
    timeout=30
)
response.raise_for_status()

metadata = response.json()

if not metadata.get("success"):
    raise RuntimeError("CKAN metadata request failed")

resources = metadata["result"]["resources"]

json_resource = next(
    (r for r in resources
     if "json" in str(r.get("format", "")).lower()),
    None
)

if json_resource is None:
    raise RuntimeError("GeoJSON resource not found")

# Always use the latest signed download URL
geojson_url = json_resource["url"]

# --------------------------------------------------
# 3. DOWNLOAD GEOJSON
# --------------------------------------------------

download = requests.get(
    geojson_url,
    headers={"User-Agent": "Mozilla/5.0"},
    timeout=120
)
download.raise_for_status()

geojson_data = download.json()

print("Total source features:", len(geojson_data["features"]))

# --------------------------------------------------
# 4. EXTRACT BICYCLE FACILITIES
# --------------------------------------------------

records = []

def extract_capacity(capacities, category):
    if not isinstance(capacities, list):
        return 0

    for item in capacities:
        if item.get("categoryType") == category:
            return item.get("total", 0)

    return 0


def extract_coordinates(geometry):
    if not isinstance(geometry, dict):
        return None, None

    for item in geometry.get("geometries", []):
        if item.get("type") == "Point":
            coords = item.get("coordinates", [])

            if len(coords) >= 2:
                longitude, latitude = coords[:2]
                return latitude, longitude

    return None, None


for feature in geojson_data["features"]:

    properties = feature.get("properties", {})

    if properties.get("parkingFacilityCategory") != "BIKE":
        continue

    address = properties.get("address", {})
    if not isinstance(address, dict):
        address = {}

    latitude, longitude = extract_coordinates(
        feature.get("geometry", {})
    )

    capacities = properties.get("capacities", [])

    records.append({
        "displayName": properties.get("displayName"),
        "parkingFacilityCategory": properties.get(
            "parkingFacilityCategory"
        ),
        "parkingFacilityType": properties.get(
            "parkingFacilityType"
        ),
        "operator": properties.get("operator"),
        "standard_capacity": extract_capacity(
            capacities, "STANDARD"
        ),
        "disabled_capacity": extract_capacity(
            capacities, "DISABLED_PARKING_SPACE"
        ),
        "reservable_capacity": extract_capacity(
            capacities, "RESERVABLE_PARKING_SPACE"
        ),
        "charging_capacity": extract_capacity(
            capacities, "WITH_CHARGING_STATION"
        ),
        "latitude": latitude,
        "longitude": longitude,
        "city": address.get("city"),
        "postal_code": address.get("postalCode"),
        "address_line": address.get("addressLine"),
        "uic": properties.get("uic"),
        "didokId": properties.get("didokId")
    })

df = pd.DataFrame(records)

print("Bicycle facilities extracted:", len(df))

# --------------------------------------------------
# 5. DATA CLEANING
# --------------------------------------------------

df["postal_code"] = (
    df["postal_code"].astype("string").str.strip()
)

# Retain records with four-digit Swiss postal codes
swiss_mask = df["postal_code"].str.fullmatch(
    r"\d{4}", na=False
)

df = df[swiss_mask].copy()

# Remove exact duplicate records
df = df.drop_duplicates().reset_index(drop=True)

# Validate coordinates
df = df[
    df["latitude"].between(-90, 90) &
    df["longitude"].between(-180, 180)
].copy()

# Validate capacity values
capacity_columns = [
    "standard_capacity",
    "disabled_capacity",
    "reservable_capacity",
    "charging_capacity"
]

for column in capacity_columns:
    df[column] = pd.to_numeric(
        df[column], errors="coerce"
    ).fillna(0)

    df = df[df[column] >= 0]

print("Clean Swiss facilities:", len(df))

# --------------------------------------------------
# 6. FEATURE ENGINEERING
# --------------------------------------------------

df["capacity_category"] = pd.cut(
    df["standard_capacity"],
    bins=[-1, 50, 200, 500, float("inf")],
    labels=["Small", "Medium", "Large", "Very Large"]
)

df["is_large_facility"] = (
    df["standard_capacity"] >= 500
)

# --------------------------------------------------
# 7. ADD COLLECTION TIMESTAMP
# --------------------------------------------------

df["collected_at"] = datetime.now(
    timezone.utc
).isoformat()

# --------------------------------------------------
# 8. SAVE CSV
# --------------------------------------------------

df.to_csv(
    "swiss_bicycle_parking.csv",
    index=False
)

# --------------------------------------------------
# 9. SAVE SQLITE DATABASE
# --------------------------------------------------

conn = sqlite3.connect("swiss_bicycle_parking.db")

df.to_sql(
    "bicycle_parking_facilities",
    conn,
    if_exists="replace",
    index=False
)

stored_count = pd.read_sql_query(
    "SELECT COUNT(*) AS total FROM bicycle_parking_facilities",
    conn
)["total"].iloc[0]

conn.close()

print("CSV saved successfully")
print("SQLite database saved successfully")
print("Database records:", stored_count)
print("Pipeline completed:", datetime.now(timezone.utc))
