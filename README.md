# Ecobici Data Analysis and Visualization

This project analyzes Ecobici bike-sharing trip data to identify patterns in station usage and visualize these insights on an interactive map.

## Overview

The primary goal is to process raw trip data, determine the most and least transited stations, and present this information visually. The output is an interactive HTML map that allows for exploration of station locations and trip density.

## Features

*   **Data Processing:** Analyzes Ecobici trip data (e.g., from `data/2025-12.csv`).
*   **Station Analysis:** Identifies the 20 most active and 20 least active Ecobici stations based on trip counts.
*   **Interactive Map Generation:** Creates `mapa_estaciones_ecobici.html` using the Folium library.
*   **Data Visualization:** The generated map includes:
    *   Markers for all Ecobici stations.
    *   Distinct markers for the most and least transited stations.
    *   A heatmap layer illustrating the density of trip origin points.

## Data Sources

*   `data/2025-12.csv`: Contains individual Ecobici trip records, including origin and destination station information.
*   `data/cicloestaciones_ecobici.csv`: Provides a comprehensive list of Ecobici stations with their geographical coordinates (latitude and longitude).

## How to Use

To generate the interactive map:

1.  Ensure you have the necessary Python libraries installed (e.g., pandas, folium).
2.  Run the main Python script: `python ecobici_viajes.py`
3.  Open the generated `mapa_estaciones_ecobici.html` file in your web browser to view the interactive map.

## Project Structure

*   `ecobici_viajes.py`: The main script that performs data analysis and map generation.
*   `data/`: Contains the raw trip data and station information CSV files.
*   `mapa_estaciones_ecobici.html`: The generated interactive map output.
*   `notas/notas.md`: Provides a detailed explanation of the script's logic, methodology, and library usage.

For a deeper understanding of the implementation details and analytical approach, please refer to `notas/notas.md`.