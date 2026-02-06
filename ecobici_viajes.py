# ============================================
# VISUALIZACIÓN DE ESTACIONES ECOBICI
# Análisis de estaciones más y menos transitadas
# ============================================

import pandas as pd
import folium
from folium import plugins
import webbrowser

# ============================================
# CONFIGURACIÓN DE RUTAS
# ============================================
DATA_DIR = r'C:\Users\Celes\Documents\general-transport-fs\data'

ARCHIVO_VIAJES = f'{DATA_DIR}\\2025-12.csv'
ARCHIVO_ESTACIONES = f'{DATA_DIR}\\cicloestaciones_ecobici.csv'

# ============================================
# CARGA DE DATOS
# ============================================
viajes_ecobici = pd.read_csv(ARCHIVO_VIAJES, encoding='latin-1')
estaciones = pd.read_csv(ARCHIVO_ESTACIONES, encoding='latin-1')

# ============================================
# PROCESAMIENTO: UNIR COORDENADAS
# ============================================
viajes = viajes_ecobici.merge(
    estaciones[['num_cicloe', 'latitud', 'longitud']],
    left_on='Ciclo_Estacion_Retiro',
    right_on='num_cicloe',
    how='left'
).rename(columns={'latitud': 'lat_origen', 'longitud': 'lon_origen'})

viajes = viajes.merge(
    estaciones[['num_cicloe', 'latitud', 'longitud']],
    left_on='Ciclo_EstacionArribo',
    right_on='num_cicloe',
    how='left',
    suffixes=('', '_destino')
).rename(columns={'latitud': 'lat_destino', 'longitud': 'lon_destino'})

viajes = viajes.drop(columns=['num_cicloe', 'num_cicloe_destino'])
viajes = viajes.dropna(subset=['lat_origen', 'lon_origen', 'lat_destino', 'lon_destino'])

# ============================================
# ANÁLISIS: TOP ESTACIONES MÁS TRANSITADAS
# ============================================
top_origenes = viajes.groupby([
    'Ciclo_Estacion_Retiro', 
    'lat_origen', 
    'lon_origen'
]).size().reset_index(name='salidas')

top_origenes = top_origenes.nlargest(20, 'salidas')

# ============================================
# ANÁLISIS: TOP ESTACIONES MENOS TRANSITADAS
# ============================================
bottom_origenes = viajes.groupby([
    'Ciclo_Estacion_Retiro', 
    'lat_origen', 
    'lon_origen'
]).size().reset_index(name='salidas')

bottom_origenes = bottom_origenes.nsmallest(20, 'salidas')

# ============================================
# CREACIÓN DEL MAPA
# ============================================
mapa = folium.Map(
    location=[19.4326, -99.1332],
    zoom_start=12,
    tiles='CartoDB dark_matter'
)

# ============================================
# MARCADORES: ESTACIONES MÁS TRANSITADAS
# ============================================
for index, fila in top_origenes.iterrows():
    tamaño = 10 + (fila['salidas'] / top_origenes['salidas'].max() * 20)
    
    folium.CircleMarker(
        location=[fila['lat_origen'], fila['lon_origen']],
        radius=tamaño,
        color='#00FF00',
        fill=True,
        fillColor='#32CD32',
        fillOpacity=0.7,
        weight=3,
        popup=f"""
            <b>🚴 Estación Más Transitada</b><br>
            ID: {fila['Ciclo_Estacion_Retiro']}<br>
            <b>Viajes iniciados: {fila['salidas']:,}</b>
        """,
        tooltip=f"🔥 {fila['salidas']:,} viajes"
    ).add_to(mapa)

# ============================================
# MARCADORES: ESTACIONES MENOS TRANSITADAS
# ============================================
for index, fila in bottom_origenes.iterrows():
    tamaño = 8 + (fila['salidas'] / bottom_origenes['salidas'].max() * 15)
    
    folium.CircleMarker(
        location=[fila['lat_origen'], fila['lon_origen']],
        radius=tamaño,
        color='#FF6347',
        fill=True,
        fillColor='#DC143C',
        fillOpacity=0.7,
        weight=3,
        popup=f"""
            <b>📉 Estación Menos Transitada</b><br>
            ID: {fila['Ciclo_Estacion_Retiro']}<br>
            <b>Viajes iniciados: {fila['salidas']:,}</b>
        """,
        tooltip=f"📊 {fila['salidas']:,} viajes"
    ).add_to(mapa)

# ============================================
# MAPA DE CALOR: DENSIDAD DE USO
# ============================================
heat_data = [[row['lat_origen'], row['lon_origen']] for idx, row in viajes.iterrows()]

plugins.HeatMap(
    heat_data,
    radius=15,
    blur=20,
    max_zoom=13,
    min_opacity=0.3,
    gradient={0.4: 'blue', 0.65: 'lime', 0.8: 'yellow', 1.0: 'red'}
).add_to(mapa)

# ============================================
# LEYENDA
# ============================================
leyenda_html = '''
<div style="position: fixed; 
            top: 10px; 
            right: 10px; 
            width: 280px; 
            background-color: rgba(0,0,0,0.9); 
            border: 3px solid #FFD700; 
            border-radius: 10px;
            z-index: 9999; 
            padding: 15px;
            color: white;
            font-family: Arial, sans-serif;">
    <h3 style="margin: 0 0 10px 0; text-align: center; color: #FFD700;">
        🚴 Estaciones Ecobici
    </h3>
    <hr style="border-color: #FFD700; margin: 10px 0;">
    
    <h4 style="margin: 10px 0 5px 0; color: #FFD700;">Estaciones Analizadas:</h4>
    
    <div style="margin: 8px 0;">
        <span style="color: #00FF00; font-size: 24px;">●</span>
        <span style="margin-left: 8px;"><b>Más transitadas</b></span>
        <br>
        <span style="margin-left: 32px; font-size: 11px; color: #AAA;">
            Mayor número de viajes iniciados
        </span>
    </div>
    
    <div style="margin: 8px 0;">
        <span style="color: #FF6347; font-size: 24px;">●</span>
        <span style="margin-left: 8px;"><b>Menos transitadas</b></span>
        <br>
        <span style="margin-left: 32px; font-size: 11px; color: #AAA;">
            Menor número de viajes iniciados
        </span>
    </div>
    
    <hr style="border-color: #FFD700; margin: 10px 0;">
    
    <p style="font-size: 10px; text-align: center; color: #AAA; margin: 5px 0;">
        📍 Tamaño del círculo = volumen de tráfico<br>
        🔥 Mapa de calor = densidad de uso general
    </p>
</div>
'''

mapa.get_root().html.add_child(folium.Element(leyenda_html))

# ============================================
# GUARDAR Y ABRIR MAPA
# ============================================
mapa.save('mapa_estaciones_ecobici.html')
webbrowser.open('mapa_estaciones_ecobici.html')