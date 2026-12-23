# swiss-bicycle-parking-pipeline
Automated Swiss bicycle parking data acquisition, preprocessing and analytics pipeline
# Smart Bicycle Parking Project – Switzerland

## Project Overview

This project develops a data acquisition, preprocessing, storage and analytics pipeline for bicycle parking facilities across Switzerland using the Swiss OpenTransportData API.

The main objective is to collect bicycle parking information, clean and transform the data, store it in an SQLite database, perform analytical queries and visualise parking facilities geographically.

## Technologies Used

- Python
- Pandas and NumPy
- SQLite
- Requests and JSON
- Matplotlib
- Folium
- Plotly
- Streamlit
- GitHub and GitHub Actions
- Google Colab

## Data Source

**Swiss OpenTransportData – Bike and Car Parking**

https://data.opentransportdata.swiss/dataset/bike-and-car-parking

The dataset contains both bicycle and car parking facilities. The project filters the records to focus on bicycle parking facilities.

## Project Implementation

### 1. Data Acquisition
- Connected to the Swiss OpenTransportData CKAN API.
- Retrieved the latest dataset metadata.
- Identified and downloaded the GeoJSON resource dynamically.
- Extracted bicycle parking facility information.

### 2. Data Preprocessing
- Filtered records using the BIKE category.
- Extracted parking capacity information.
- Extracted latitude and longitude coordinates.
- Removed exact duplicate records.
- Validated coordinates and capacity values.
- Prepared structured data for database storage.

### 3. Database Development
- Created an SQLite database named `swiss_bicycle_parking.db`.
- Created the `bicycle_parking_facilities` table.
- Stored 1,567 processed bicycle parking facility records.
- Used SQL queries to retrieve and analyse parking information.

### 4. Data Analytics
- Analysed parking capacity by city.
- Identified cities with the highest recorded bicycle parking capacity.
- Categorised facilities into Small, Medium, Large and Very Large.
- Created visualisations to understand the dataset.

### 5. Testing
- Implemented unit tests for capacity extraction, coordinate extraction and facility categorisation.
- Successfully passed 10 out of 10 unit tests.
- Performed SQLite database integration testing.
- Verified database insertion and retrieval operations.

### 6. Interactive Map
- Used Folium to create an interactive map of Switzerland.
- Displayed bicycle parking facilities using geographical coordinates.
- Added facility names, cities and capacity information to map popups.
- Implemented city-based filtering.
- Used marker colours to represent parking capacity categories.

### 7. Automated Pipeline
- Maintained the project in GitHub.
- Configured GitHub Actions to execute the data pipeline automatically.
- Used a GitHub secret for API authentication.

## Project Results

| Metric | Result |
|---|---:|
| Total GeoJSON records | 2,876 |
| Bicycle facilities identified | 1,611 |
| Final processed facilities | 1,567 |
| Cities covered | 717 |
| Total recorded capacity | 104,271 |
| Unit tests passed | 10/10 |
| Valid geographical coordinates | 1,567 |

## Dashboard Development

The next stage is to develop a professional interactive web dashboard using Streamlit.

Planned dashboard features:

- Summary cards showing total facilities, capacity and cities.
- Interactive city and facility-type filters.
- City-wise parking capacity charts.
- Facility capacity distribution charts.
- Interactive Switzerland parking map.
- Searchable facility information table.
- CSV data download functionality.

## Important Project Limitation

The available bicycle parking records did not provide usable live occupancy information in the analysed dataset snapshot. Therefore, the project displays recorded parking capacity rather than real-time available spaces.

## Future Improvements

- Integrate reliable real-time bicycle parking occupancy data if available.
- Improve geographical visualisation.
- Add additional analytical features.
- Deploy the Streamlit dashboard as a public web application.

## Conclusion

This project demonstrates an end-to-end data engineering and analytics workflow, from API-based data acquisition to preprocessing, database management, automated execution, testing and geographical visualisation. It provides a structured foundation for future smart bicycle parking analytics in Switzerland.















chtgpt link :https://chatgpt.com/share/6b2c3765-8e70-83eb-bc96-28bbb688cef0
