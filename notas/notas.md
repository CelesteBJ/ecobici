# Análisis del Script `ecobici_viajes.py`

Este script realiza un análisis completo de los datos de viajes de Ecobici, desde la carga y limpieza de datos hasta la visualización geográfica interactiva. A continuación se detalla el funcionamiento de cada paso.

---

### PASO 1: IMPORTAR LIBRERÍAS

```python
import pandas as pd
import folium
from folium import plugins
import webbrowser
```

-   **`pandas`**: Es la librería fundamental para la manipulación y análisis de datos en Python. Se utiliza aquí para cargar los archivos CSV y para limpiar, unir y agrupar los datos de los viajes y las estaciones. Su estructura de datos principal es el DataFrame.
-   **`folium`**: Una potente librería para crear mapas interactivos. Permite dibujar datos sobre un mapa de Leaflet.js de forma sencilla. Se usará para generar el mapa base, dibujar las rutas y marcar las estaciones.
-   **`folium.plugins`**: Contiene funcionalidades adicionales para `folium`. En este caso, se usa para crear el `HeatMap` (mapa de calor) que muestra la densidad de uso de las estaciones.
-   **`webbrowser`**: Un módulo estándar de Python que permite abrir páginas web en el navegador por defecto del sistema operativo. Se usa al final para abrir automáticamente el mapa HTML generado.

---

### PASO 2: CARGAR LOS ARCHIVOS CSV

```python
viajes_ecobici = pd.read_csv(r'G:\PRACTICE\2025-12.csv', encoding='latin-1')
estaciones = pd.read_csv(r'G:\PRACTICE\cicloestaciones_ecobici.csv', encoding='latin-1')
```

-   Se utiliza la función `pd.read_csv` de Pandas para cargar dos archivos:
    1.  **`2025-12.csv`**: Contiene el registro de cada viaje individual realizado, especificando la estación de retiro y la de arribo.
    2.  **`cicloestaciones_ecobici.csv`**: Es un catálogo de todas las cicloestaciones, que incluye su número de identificación (`num_cicloe`), nombre, y lo más importante, sus coordenadas geográficas (`latitud` y `longitud`).
-   `encoding='latin-1'`: Se especifica esta codificación de caracteres porque los archivos CSV pueden contener caracteres especiales (como acentos o 'ñ') que no se interpretan correctamente con la codificación por defecto (UTF-8).

---

### PASO 3: UNIR DATOS PARA OBTENER COORDENADAS

Este es el paso más crucial de la preparación de datos. El objetivo es agregar las coordenadas de inicio y fin a cada registro de viaje.

```python
# 1. Añadir coordenadas de ORIGEN
viajes = viajes_ecobici.merge(
    estaciones[['num_cicloe', 'latitud', 'longitud']],
    left_on='Ciclo_Estacion_Retiro',
    right_on='num_cicloe',
    how='left'
).rename(columns={'latitud': 'lat_origen', 'longitud': 'lon_origen'})

# 2. Añadir coordenadas de DESTINO
viajes = viajes.merge(
    estaciones[['num_cicloe', 'latitud', 'longitud']],
    left_on='Ciclo_EstacionArribo',
    right_on='num_cicloe',
    how='left',
    suffixes=('', '_destino')
).rename(columns={'latitud': 'lat_destino', 'longitud': 'lon_destino'})

# 3. Limpieza final
viajes = viajes.drop(columns=['num_cicloe', 'num_cicloe_destino'])
viajes = viajes.dropna(subset=['lat_origen', 'lon_origen', 'lat_destino', 'lon_destino'])
```

1.  **Primer `merge`**: Se une el DataFrame `viajes_ecobici` con el de `estaciones`.
    -   `left_on='Ciclo_Estacion_Retiro'`: Se usa la columna que indica la estación de *salida* del viaje.
    -   `right_on='num_cicloe'`: Se usa la columna que identifica a la estación en el catálogo.
    -   `how='left'`: Se asegura de mantener todos los registros de viajes, incluso si (hipotéticamente) una estación no tuviera coordenadas.
    -   `.rename(...)`: Se renombra las columnas `latitud` y `longitud` a `lat_origen` y `lon_origen` para saber que corresponden al punto de partida.

2.  **Segundo `merge`**: Se repite el proceso, pero esta vez para las estaciones de *llegada*.
    -   `left_on='Ciclo_EstacionArribo'`: Se une usando la columna de la estación de destino.
    -   `suffixes=('', '_destino')`: Como las columnas `num_cicloe`, `latitud` y `longitud` ya existen, este parámetro ayuda a diferenciarlas, añadiendo el sufijo `_destino` a las nuevas columnas del segundo merge.
    -   `.rename(...)`: Se renombra la nueva `latitud` a `lat_destino` y `longitud` a `lon_destino`.

3.  **Limpieza (`drop` y `dropna`)**:
    -   Se eliminan las columnas `num_cicloe` y `num_cicloe_destino`, que ya no son necesarias.
    -   Se eliminan todas las filas (`viajes`) donde falte alguna de las cuatro coordenadas. Esto garantiza que solo se procesen viajes con un origen y un destino geográfico válido.

---

### PASO 4: IDENTIFICAR TOP ESTACIONES

```python
# Contar salidas
top_origenes = viajes.groupby(['Ciclo_Estacion_Retiro', 'lat_origen', 'lon_origen']).size().reset_index(name='salidas')
top_origenes = top_origenes.nlargest(20, 'salidas')

# Contar llegadas
top_destinos = viajes.groupby(['Ciclo_EstacionArribo', 'lat_destino', 'lon_destino']).size().reset_index(name='llegadas')
top_destinos = top_destinos.nlargest(20, 'llegadas')
```

-   Se usa `groupby()` para agrupar todos los viajes por estación.
-   **Orígenes**: Agrupa por la estación de retiro y sus coordenadas. `.size()` cuenta cuántos viajes (filas) hay en cada grupo, dándonos el total de **salidas** por estación.
-   **Destinos**: Hace lo mismo pero agrupando por la estación de arribo, dándonos el total de **llegadas**.
-   `.nlargest(20, '...')`: De la lista de todas las estaciones agrupadas, esta función de Pandas ordena por el número de salidas/llegadas y se queda únicamente con las 20 más altas.

---

### PASO 5: IDENTIFICAR TOP RUTAS

```python
flujos = viajes.groupby([...]).size().reset_index(name='num_viajes')
top_rutas = flujos.nlargest(50, 'num_viajes')
```

-   El proceso es similar al paso anterior, pero aquí se agrupa por la **combinación de estación de origen y estación de destino**.
-   Esto permite contar cuántos viajes se realizaron para cada ruta específica (por ejemplo, de la estación 5 a la 20).
-   `nlargest(50, 'num_viajes')` selecciona las 50 rutas más transitadas.

---

### PASO 6: CREAR EL MAPA BASE

```python
mapa = folium.Map(
    location=[19.4326, -99.1332],
    zoom_start=12,
    tiles='CartoDB dark_matter'
)
```

-   Se inicializa un mapa de `folium`.
-   `location`: Coordenadas donde se centrará el mapa inicialmente (centro de la Ciudad de México).
-   `zoom_start`: El nivel de zoom inicial.
-   `tiles='CartoDB dark_matter'`: Define el estilo visual del mapa. En este caso, es un tema oscuro que hace que los colores brillantes de las rutas y marcadores resalten.

---

### PASO 7: DIBUJAR SOLO LAS TOP 50 RUTAS

```python
# Normalizar viajes para calcular intensidad
intensidad = (fila['num_viajes'] - min_viajes) / (max_viajes - min_viajes)

# Asignar color y grosor según intensidad
if intensidad > 0.66:
    color = '#FF1493' # Muy transitada
    # ...
else:
    color = '#00FFFF' # Poco transitada

# Dibujar línea
folium.PolyLine(locations=[...], color=color, ...).add_to(mapa)
```

-   Se recorren las 50 rutas más populares. Para cada una:
    1.  **Normalización**: Se calcula la "intensidad" de la ruta. Es una fórmula que convierte el número de viajes a una escala de 0 a 1 (donde 0 es el mínimo de viajes de las top 50 y 1 es el máximo). Esto permite comparar visualmente la popularidad.
    2.  **Estilo condicional**: Usando la `intensidad`, se asigna un color y grosor a la línea. Las rutas más transitadas (intensidad alta) se dibujan más gruesas y con un color magenta/rosa, mientras que las menos transitadas son delgadas y de color cian.
    3.  **Dibujo**: `folium.PolyLine` dibuja una línea en el mapa entre las coordenadas de origen y destino.
    4.  `popup` y `tooltip`: Se añaden datos interactivos. Al pasar el mouse (`tooltip`) se ve el número de viajes, y al hacer clic (`popup`) se muestra información detallada de la ruta.

---

### PASO 8 y 9: MARCAR TOP ESTACIONES (VERDE Y ROJO)

```python
# Calcular tamaño
tamaño = 10 + (fila['salidas'] / top_origenes['salidas'].max() * 20)

# Dibujar círculo
folium.CircleMarker(
    location=[...],
    radius=tamaño,
    color='PaleGreen', # Verde para origen
    ...
).add_to(mapa)
```

-   Estos dos pasos son casi idénticos, uno para las estaciones de origen (verde) y otro para las de destino (rojo).
-   Se recorren las 20 estaciones top de cada categoría.
-   **Tamaño dinámico**: El radio (`tamaño`) del círculo que marca la estación se calcula en proporción a su popularidad. La estación más popular tendrá el círculo más grande.
-   **Dibujo**: `folium.CircleMarker` es ideal para dibujar círculos cuyo radio se mide en píxeles y no cambia con el zoom. Se usan colores distintos para diferenciar orígenes de destinos.
-   `popup` y `tooltip` ofrecen información interactiva sobre cada estación.

---

### PASO 10: AGREGAR MAPA DE CALOR

```python
heat_data = [[row['lat_origen'], row['lon_origen']] for idx, row in viajes.iterrows()]

plugins.HeatMap(
    heat_data,
    radius=15,
    gradient={0.4: 'blue', 0.65: 'lime', 0.8: 'yellow', 1.0: 'red'}
).add_to(mapa)
```

-   Se crea una lista de listas `heat_data` que contiene las coordenadas de **todos los puntos de partida de los viajes**.
-   `plugins.HeatMap` usa esta lista para dibujar una capa de calor sobre el mapa. Las áreas con mayor concentración de puntos (es decir, donde se inician más viajes) aparecerán "más calientes" (amarillas/rojas), y las de menor densidad, "más frías" (azules/verdes), según el `gradient` definido.

---

### PASO 11: AGREGAR LEYENDA

```python
leyenda_html = '''
<div style="position: fixed; ...">
    <h3>Top Estaciones y Rutas</h3>
    ...
</div>
'''
mapa.get_root().html.add_child(folium.Element(leyenda_html))
```

-   Dado que `folium` no tiene una función de leyenda simple para este tipo de visualización compleja, se crea una manualmente usando HTML y CSS.
-   El string `leyenda_html` contiene el código de un `div` que se posiciona de forma fija en la esquina superior derecha del mapa.
-   Dentro del `div`, se explica qué significa cada color de línea y de marcador.
-   La línea `mapa.get_root().html.add_child(...)` es una forma avanzada de inyectar este bloque de HTML directamente en el archivo final del mapa.

---

### PASO 12: GUARDAR Y ABRIR

```python
mapa.save('mapa_top_estaciones_rutas.html')
webbrowser.open('mapa_top_estaciones_rutas.html')
```

-   `mapa.save()`: Genera un archivo HTML autocontenido con el mapa interactivo y todos sus datos.
-   `webbrowser.open()`: Abre este archivo HTML en el navegador web predeterminado, permitiendo al usuario ver e interactuar con el resultado final inmediatamente después de que el script termine de ejecutarse.