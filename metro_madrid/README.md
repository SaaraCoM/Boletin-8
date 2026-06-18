# Metro Madrid — Explorador de Red

Aplicación de escritorio para modelar y explorar la red del Metro de Madrid
a partir de un archivo Excel. Desarrollada con Python 3, PySide6 y openpyxl.

## Estructura del proyecto

```
metro_madrid/
├── main.py                          # Punto de entrada
├── aplicacion/
│   └── controlador.py               # Capa intermedia UI ↔ dominio
├── dominio/
│   ├── lineas.py                    # Vista por líneas
│   ├── estaciones.py                # Vista por estaciones
│   ├── red_metro.py                 # Fachada + grafo + conectividad
│   └── excepciones.py              # Excepciones propias del dominio
├── infraestructura/
│   └── lector_excel.py             # Lectura y validación del Excel
├── interfaz/
│   ├── ventana_principal.py        # Ventana principal (dashboard)
│   ├── estilos.py                  # Paleta de colores y QSS
│   └── componentes.py             # Widgets reutilizables
├── recursos/
│   └── README_RECURSOS.md          # Info sobre recursos multimedia
├── tests/
│   └── test_red_metro.py           # Pruebas unitarias
├── requirements.txt
└── README.md
```

## Requisitos

- Python 3.9 o superior.
- PySide6 >= 6.5.0
- openpyxl >= 3.1.0

## Instalación

```bash
cd metro_madrid
pip install -r requirements.txt
```

## Ejecución

```bash
cd metro_madrid
python main.py
```

Se abrirá la ventana de la aplicación. Usa el botón **"Cargar Excel"** en
el Dashboard para seleccionar el archivo `.xlsx` con los datos del metro.

## Formato esperado del Excel

El archivo Excel debe tener **una hoja** con la siguiente estructura:

| Columna A (Línea) | Columna B (Estaciones)             | Columna C (Total) |
|--------------------|-------------------------------------|--------------------|
| Linea 1            | Estación A, Estación B, Estación C | 3                  |
| Linea 2            | Estación D, Estación E             | 2                  |

### Reglas

- **Fila 1**: cabecera (se ignora automáticamente).
- **Columna A**: nombre de la línea (texto).
- **Columna B**: estaciones separadas por comas, en orden.
- **Columna C**: número esperado de paradas (entero). Se usa para validación.
- Para **líneas circulares**: la primera y última estación deben ser la misma.
  El conteo en columna C debe ser el número de entradas menos 1.
- Las filas vacías se ignoran.

### Ejemplo mínimo

| Línea     | Estaciones                                  | Total Paradas |
|-----------|---------------------------------------------|---------------|
| Linea 1   | Sol, Gran Vía, Tribunal, Bilbao             | 4             |
| Linea 6   | Laguna, Oporto, Pacífico, Laguna            | 3             |
| Ramal     | Ópera, Príncipe Pío                         | 2             |

## Modelo de clases

### `Lineas`
Vista ordenada por línea. Cada línea tiene un nombre y una lista
ordenada de estaciones. Permite conversión a `Estaciones`, detección
de circularidad y eliminación no destructiva.

### `Estaciones`
Vista por estación. Cada estación conoce en qué líneas aparece.
Almacena internamente vecinos por línea para permitir la reconstrucción
inversa a `Lineas`.

### `RedMetro`
Fachada que mantiene ambas vistas consistentes. Modela la red como
un **grafo no dirigido** donde las estaciones son nodos y las
conexiones son aristas entre estaciones consecutivas. Implementa
BFS para comprobar conectividad.

### `LectorExcelMetro`
Lee y valida el archivo Excel. Transforma los datos crudos en
un objeto `Lineas`.

### `Controlador`
Capa intermedia entre la interfaz gráfica y el dominio. Captura
errores y devuelve mensajes legibles.

## Métrica de criticidad

La criticidad de una línea mide el impacto de su eliminación sobre
la conectividad de la red:

```
criticidad(línea) = componentes_sin_línea − componentes_originales
```

- **Valor 0**: la red sigue igual de conexa tras eliminar la línea.
- **Valor positivo**: la eliminación fragmenta la red. Cuanto mayor
  el valor, más crítica es la línea para mantener la conectividad.

La eliminación es **no destructiva**: se crea una nueva `RedMetro`
sin las conexiones de la línea indicada. Las estaciones se conservan
como nodos del grafo, aunque puedan quedar aisladas, y la red original
no se modifica.

## Ejecución de tests

```bash
cd metro_madrid
python -m unittest tests.test_red_metro -v
```

### Casos de prueba incluidos

1. Conversión `Lineas → Estaciones`.
2. Igualdad lógica de `Lineas`.
3. Igualdad lógica de `Estaciones`.
4. Detección de línea circular.
5. Estaciones que comparten línea.
6. Estaciones con más líneas.
7. Red conexa / no conexa.
8. Quitar línea de forma no destructiva.
9. Criticidad de una línea.
10. Reconstrucción `Estaciones → Lineas`.

## Limitaciones conocidas

- La aplicación no incluye coordenadas geográficas de las estaciones.
- No calcula rutas entre estaciones (sólo conectividad).
- La línea 12 (MetroSur) es circular en la realidad, pero si el Excel
  no repite la primera estación al final, no se detecta como circular.
- La interfaz usa emojis Unicode como iconos; su visualización depende
  del sistema operativo.

## Posibles ampliaciones

- **Coordenadas geográficas**: añadir latitud/longitud a cada estación
  para visualización en mapa.
- **Rutas con transbordos**: implementar Dijkstra/BFS para encontrar
  la ruta más corta entre dos estaciones.
- **Estación más cercana**: dado un punto geográfico, encontrar la
  estación más cercana.
- **Línea más larga**: ranking de líneas por número de estaciones.
- **Exportación**: generar informes en PDF o CSV.
- **Historial de cambios**: registrar las simulaciones de eliminación.

## Pseudocodigo por funcion

Esta seccion resume el funcionamiento interno de las funciones y metodos del
codigo fuente de la aplicacion. No incluye los metodos de `tests/`, porque esos
son casos de prueba y no forman parte del flujo principal del programa.

### `main.py`

```text
main():
    crear QApplication con los argumentos del sistema
    configurar la fuente por defecto
    crear VentanaPrincipal
    mostrar la ventana
    ejecutar el bucle de eventos de Qt
    salir con el codigo devuelto por la aplicacion
```

### `dominio/lineas.py`

```text
Lineas.__init__(datos):
    crear diccionario interno vacio
    para cada linea recibida:
        guardar una copia de su lista de estaciones

Lineas.datos:
    crear diccionario copia
    para cada linea interna:
        copiar su lista de estaciones
    devolver la copia

Lineas.a_estaciones():
    crear estructuras lineas_por_estacion y vecinos_por_linea
    para cada linea:
        detectar si es circular
        quitar la estacion repetida final si es circular
        para cada estacion:
            registrar que la linea pasa por esa estacion
            calcular estacion anterior y siguiente
            guardar esos vecinos por linea
    devolver Estaciones con las dos estructuras

Lineas.es_circular(nombre_linea):
    validar que la linea existe
    si tiene menos de dos estaciones, devolver False
    devolver si primera estacion es igual a ultima estacion

Lineas.obtener_estaciones(nombre_linea):
    validar que la linea existe
    devolver copia de sus estaciones

Lineas.nombres_lineas():
    obtener nombres de lineas
    ordenarlos alfabeticamente
    devolverlos

Lineas.numero_lineas():
    devolver cantidad de lineas guardadas

Lineas.numero_estaciones_de_linea(nombre_linea):
    validar que la linea existe
    contar sus estaciones
    si es circular, restar la estacion final repetida
    devolver cantidad real

Lineas.numero_estaciones_unicas():
    crear conjunto vacio
    recorrer todas las estaciones de todas las lineas
    guardar cada estacion en el conjunto
    devolver tamano del conjunto

Lineas.linea_mas_larga():
    si no hay lineas, devolver cadena vacia
    tomar la primera linea como mayor provisional
    recorrer lineas ordenadas
    si una linea tiene mas estaciones que la mayor, actualizar mayor
    devolver nombre de la mayor

Lineas.linea_mas_corta():
    si no hay lineas, devolver cadena vacia
    tomar la primera linea como menor provisional
    recorrer lineas ordenadas
    si una linea tiene menos estaciones que la menor, actualizar menor
    devolver nombre de la menor

Lineas.sin_linea(nombre_linea):
    validar que la linea existe
    copiar todas las lineas excepto la indicada
    devolver nueva instancia Lineas con esos datos

Lineas.__eq__(otro):
    si otro no es Lineas, devolver False
    comparar diccionarios internos

Lineas.__repr__():
    devolver texto resumen con numero de lineas

Lineas._validar_linea_existe(nombre_linea):
    si la linea no esta en los datos:
        lanzar LineaNoExistenteError
```

### `dominio/estaciones.py`

```text
Estaciones.__init__(lineas_por_estacion, vecinos_por_linea):
    crear diccionario interno de estaciones
    para cada estacion:
        copiar el conjunto de lineas donde aparece
    guardar vecinos_por_linea si existe; si no, guardar diccionario vacio

Estaciones.a_lineas():
    si no hay informacion de vecinos:
        lanzar InformacionInsuficienteError
    para cada linea:
        buscar estacion inicial sin anterior
        si todas tienen anterior, tratar como circular y elegir la primera
        recorrer estaciones siguiendo el vecino siguiente
        cerrar ciclo si vuelve al inicio
        guardar orden reconstruido
    devolver Lineas con los datos reconstruidos

Estaciones.comparten_linea(estacion_1, estacion_2):
    validar que ambas estaciones existen
    recorrer lineas de la primera
    si alguna tambien esta en la segunda, devolver True
    devolver False

Estaciones.lineas_comunes(estacion_1, estacion_2):
    validar ambas estaciones
    crear lista de lineas presentes en las dos
    ordenar lista
    devolverla

Estaciones.estaciones_con_mas_lineas():
    si no hay estaciones, devolver lista vacia
    calcular maximo de lineas por estacion
    recopilar estaciones que tienen ese maximo
    ordenar y devolver

Estaciones.estaciones_compartidas():
    crear lista resultado
    para cada estacion:
        ordenar sus lineas
        si pertenece a mas de una linea:
            guardar nombre, cantidad y lineas
    ordenar por cantidad y nombre
    devolver resultado

Estaciones.lineas_de_estacion(nombre_estacion):
    validar estacion
    devolver copia del conjunto de lineas

Estaciones.nombres_estaciones():
    obtener nombres
    ordenar alfabeticamente
    devolverlos

Estaciones.numero_estaciones():
    devolver cantidad de estaciones

Estaciones.max_lineas_por_estacion():
    si no hay estaciones, devolver 0
    recorrer estaciones y conservar la mayor cantidad de lineas
    devolver maximo

Estaciones.__eq__(otro):
    si otro no es Estaciones, devolver False
    comparar diccionarios de lineas por estacion

Estaciones.__repr__():
    devolver texto resumen con numero de estaciones

Estaciones._validar_estacion_existe(nombre_estacion):
    si la estacion no existe:
        lanzar EstacionNoExistenteError

Estaciones._clave_estacion_compartida(elemento):
    separar nombre, cantidad y lineas
    devolver clave (cantidad, nombre)
```

### `dominio/red_metro.py`

```text
RedMetro.__init__(lineas):
    guardar vista Lineas
    convertirla a vista Estaciones

RedMetro.quitar_linea(nombre):
    pedir a Lineas una copia sin esa linea activa
    crear nueva RedMetro con las estaciones originales preservadas
    devolver red sin conexiones de esa linea

RedMetro.es_conexo():
    devolver si el numero de componentes es 1

RedMetro.numero_componentes():
    calcular componentes conexas
    devolver su cantidad

RedMetro.componentes_conexas():
    construir adyacencia del grafo
    ordenar estaciones
    para cada estacion no visitada:
        hacer BFS desde ella
        marcar componente como visitada
        ordenar componente y guardarla
    devolver componentes

RedMetro._contar_componentes():
    devolver numero_componentes()

RedMetro._bfs(inicio, adyacencia, visitados):
    iniciar cola con inicio
    mientras la cola no este vacia:
        sacar estacion actual
        recorrer vecinos ordenados
        marcar y encolar vecinos no visitados

RedMetro._bfs_con_resultado(inicio, adyacencia):
    hacer BFS desde inicio
    guardar cada estacion visitada en resultado
    devolver resultado

RedMetro._construir_adyacencia():
    crear diccionario de sets
    para cada linea:
        obtener estaciones visibles
        crear nodo por estacion
        conectar estaciones consecutivas en ambos sentidos
        si es circular, conectar ultima con primera
    devolver adyacencia

RedMetro.camino_mas_corto(origen, destino):
    calcular ruta_mas_corta
    devolver solo la lista de estaciones

RedMetro.ruta_mas_corta(origen, destino):
    validar origen y destino
    si son iguales, devolver ruta de una estacion
    construir adyacencia con informacion de lineas
    hacer BFS desde origen
    guardar estacion anterior y linea usada para llegar
    si aparece destino, reconstruir ruta completa
    si no hay camino, devolver ruta vacia

RedMetro.criticidad_linea(nombre):
    validar que la linea existe
    contar componentes originales
    crear red sin las conexiones de la linea
    contar componentes tras eliminarla
    devolver diferencia como float

RedMetro.criticidades_lineas():
    calcular criticidad de cada linea
    ordenar de mayor a menor criticidad
    devolver lista

RedMetro.estaciones_compartidas():
    delegar en Estaciones.estaciones_compartidas()

RedMetro._reconstruir_camino(origen, destino, anteriores):
    empezar camino en destino
    retroceder usando anteriores hasta origen
    insertar cada estacion al principio
    devolver camino

RedMetro._construir_adyacencia_con_lineas():
    crear diccionario estacion -> vecino -> lineas
    para cada linea:
        obtener estaciones visibles
        crear nodos
        agregar aristas con el nombre de la linea
        cerrar arista circular si corresponde
    devolver adyacencia

RedMetro._agregar_arista_con_linea(adyacencia, estacion_a, estacion_b, linea):
    asegurar entrada para estacion_a hacia estacion_b
    asegurar entrada para estacion_b hacia estacion_a
    guardar linea en ambos sentidos

RedMetro._reconstruir_ruta(origen, destino, anteriores, adyacencia):
    reconstruir estaciones desde destino hasta origen
    reconstruir lineas usadas en cada tramo
    optimizar continuidad de lineas
    agrupar pasos por linea
    devolver diccionario final de ruta

RedMetro._optimizar_lineas_ruta(estaciones, lineas_llegada, adyacencia):
    recorrer tramos consecutivos
    si cambia la linea pero la linea anterior tambien sirve en el tramo siguiente:
        conservar linea anterior para evitar transbordo innecesario

RedMetro._agrupar_pasos_ruta(estaciones, lineas_llegada):
    recorrer lineas de llegada
    agrupar tramos consecutivos con la misma linea
    crear paso con origen, destino, estaciones y paradas
    devolver pasos

RedMetro._crear_ruta(origen, destino, estaciones, pasos):
    calcular paradas
    calcular transbordos
    estimar tiempo como 2 minutos por parada y 4 por transbordo
    devolver diccionario de ruta

RedMetro._clave_criticidad(elemento):
    devolver clave (valor, nombre)

RedMetro.comparten_linea(estacion_1, estacion_2):
    delegar en Estaciones.comparten_linea()

RedMetro.lineas_comunes(estacion_1, estacion_2):
    delegar en Estaciones.lineas_comunes()

RedMetro.estaciones_con_mas_lineas():
    delegar en Estaciones.estaciones_con_mas_lineas()

RedMetro.es_circular(nombre_linea):
    delegar en Lineas.es_circular()

RedMetro.lineas_de_estacion(nombre_estacion):
    delegar en Estaciones.lineas_de_estacion()

RedMetro.__repr__():
    devolver texto resumen con numero de lineas y estaciones
```

### `infraestructura/lector_excel.py`

```text
LectorExcelMetro.leer(ruta):
    validar que el archivo existe y tiene extension permitida
    abrir workbook con openpyxl
    tomar hoja activa
    extraer filas validas
    cerrar workbook
    si no hay filas, lanzar ExcelVacioError
    validar conteos declarados
    construir diccionario linea -> estaciones
    devolver Lineas

LectorExcelMetro.validar_conteos(datos_crudos):
    crear lista de errores
    para cada linea:
        calcular cantidad real de estaciones
        si es circular, no contar la repeticion final
        comparar con conteo declarado cuando exista
        si no coincide, agregar error
    si hay errores:
        lanzar ConteoInconsistenteError con detalle

LectorExcelMetro._extraer_filas(hoja):
    recorrer filas de la hoja
    saltar cabecera si parece cabecera
    saltar filas vacias
    leer nombre de linea
    validar columna de estaciones
    separar estaciones por comas y limpiar espacios
    validar que haya estaciones
    leer conteo de columna C si es entero
    guardar tupla (linea, estaciones, conteo)
    devolver datos

LectorExcelMetro._validar_archivo_existe(ruta):
    si la ruta no existe, lanzar FileNotFoundError
    comprobar extension
    si no esta permitida, lanzar FormatoExcelNoSoportadoError
```

### `aplicacion/catalogo_lovely.py`

```text
CatalogoLovelyMetro.id_linea(nombre_linea):
    normalizar texto
    si es Ramal, devolver R
    si contiene ML, extraer numero y devolver MLn
    si contiene numero, devolver Ln
    si no, devolver texto en mayusculas

CatalogoLovelyMetro.color_linea(nombre_linea):
    calcular identificador
    si existe color oficial, devolverlo
    si no, calcular indice con codigos de caracteres
    devolver color extra segun modulo

CatalogoLovelyMetro.orden_linea(nombre_linea):
    calcular identificador
    ordenar primero lineas L numericas
    despues Metro Ligero
    despues Ramal
    despues otros identificadores

CatalogoLovelyMetro.nombre_visible_linea(nombre_linea, estaciones, circular):
    calcular prefijo visible
    si es circular, devolver prefijo con Circular
    quitar repeticion circular si procede
    si hay extremos, devolver prefijo con origen y destino
    si no, devolver prefijo

CatalogoLovelyMetro.estaciones_visibles(estaciones, circular):
    copiar estaciones
    si es circular y primera igual a ultima:
        quitar ultima repetida
    devolver copia visible

CatalogoLovelyMetro.coordenada_estacion(estacion):
    si la estacion tiene coordenada directa, devolverla
    si tiene alias, devolver coordenada del alias
    si no hay dato, devolver None

CatalogoLovelyMetro.coordenadas_disponibles():
    copiar diccionario de coordenadas
    devolver copia

CatalogoLovelyMetro._extraer_primer_numero(texto):
    recorrer caracteres
    acumular digitos consecutivos
    devolver primer bloque numerico encontrado

CatalogoLovelyMetro._extraer_numero_despues_de(texto, marca):
    buscar posicion de la marca
    si no aparece, devolver cadena vacia
    recorrer desde el final de la marca
    acumular digitos hasta que termine el bloque
    devolver numero encontrado
```

### `aplicacion/geocodificacion.py`

```text
ServicioGeocodificacionMadrid.geocodificar(direccion):
    limpiar texto
    si esta vacio, devolver diccionario vacio
    construir URL de Nominatim con Madrid, Espana
    crear peticion HTTP con cabeceras
    leer respuesta JSON
    si no hay resultados, devolver diccionario vacio
    devolver latitud, longitud y etiqueta del primer resultado

ServicioGeocodificacionMadrid.estacion_mas_cercana(latitud, longitud, estaciones):
    iniciar mejor estacion vacia
    para cada estacion:
        obtener coordenada conocida
        si no hay coordenada, continuar
        calcular distancia
        si es la primera o mejora la distancia:
            actualizar mejor estacion y distancia
    si no se encontro estacion, devolver diccionario vacio
    devolver nombre y distancia en km

ServicioGeocodificacionMadrid._distancia_km(lat_a, lon_a, lat_b, lon_b):
    convertir diferencias a radianes
    aplicar formula haversine
    devolver distancia sobre radio terrestre
```

### `aplicacion/controlador.py`

```text
Controlador.__init__():
    iniciar red sin cargar
    iniciar ruta de Excel vacia
    crear lector de Excel
    crear servicio de geocodificacion

Controlador.cargar_excel(ruta):
    intentar leer Lineas desde Excel
    crear RedMetro
    guardar ruta cargada
    devolver mensaje con resumen
    capturar errores conocidos y devolver mensajes legibles

Controlador.hay_datos_cargados():
    devolver si existe RedMetro

Controlador.obtener_ruta_cargada():
    si hay ruta guardada, devolverla
    si no, devolver cadena vacia

Controlador.obtener_resumen():
    si no hay red, devolver diccionario vacio
    calcular estaciones top, componentes y compartidas
    devolver metricas principales

Controlador.obtener_nombres_lineas():
    si no hay red, devolver lista vacia
    obtener lineas y ordenarlas con CatalogoLovelyMetro

Controlador.obtener_nombres_estaciones():
    si no hay red, devolver lista vacia
    devolver estaciones ordenadas

Controlador.obtener_estaciones_de_linea(nombre_linea):
    si no hay red, devolver lista vacia
    intentar devolver estaciones de la linea
    si la linea no existe, devolver lista vacia

Controlador.obtener_datos_tabla_lineas():
    si no hay red, devolver lista vacia
    para cada linea:
        calcular numero real de estaciones
        guardar nombre, cantidad y si es circular
    devolver filas

Controlador.obtener_lineas_presentacion():
    si no hay red, devolver lista vacia
    para cada linea:
        calcular id, color, nombre visible, estaciones visibles y estado
        guardar diccionario de presentacion
    devolver lista

Controlador.obtener_lineas_de_estacion(nombre_estacion):
    si no hay red, devolver conjunto vacio
    devolver lineas de la estacion

Controlador.obtener_datos_estaciones():
    si no hay red, devolver lista vacia
    para cada estacion:
        ordenar lineas
        convertir lineas a ids visuales
        marcar si es transbordo
        crear fila de tabla
    devolver filas

Controlador.obtener_estaciones_presentacion():
    si no hay red, devolver lista vacia
    para cada estacion:
        obtener lineas, ids, colores y estado de transbordo
        guardar diccionario
    ordenar por nombre
    devolver lista

Controlador.obtener_datos_mapa(filtro_linea):
    si no hay red, devolver lista vacia
    para cada linea:
        si el filtro no coincide, saltar
        guardar nombre, estaciones y circularidad
    devolver lista

Controlador.obtener_mapa_presentacion(filtro_linea):
    si no hay red, devolver lista vacia
    obtener lineas de presentacion
    aplicar filtro si existe
    devolver lista filtrada

Controlador.obtener_criticidades():
    si no hay red, devolver lista vacia
    calcular criticidad de todas las lineas
    buscar valor maximo
    para cada linea:
        calcular componentes tras eliminarla
        calcular indice relativo
        clasificar estado
        guardar diccionario de analisis
    devolver lista

Controlador.obtener_componentes():
    si no hay red, devolver lista vacia
    devolver componentes conexas

Controlador.obtener_estaciones_compartidas():
    si no hay red, devolver lista vacia
    devolver estaciones compartidas

Controlador.obtener_vecinos_estacion(estacion, limite):
    si no hay red, devolver lista vacia
    para cada linea:
        obtener estaciones visibles
        si estacion no esta, continuar
        calcular anterior y siguiente segun circularidad
        guardar datos visuales del vecino
        si se alcanza limite, devolver resultado
    devolver resultado

Controlador.obtener_lineas_circulares_presentacion():
    filtrar lineas de presentacion donde circular sea True
    devolver resultado

Controlador.obtener_linea_mas_larga_presentacion():
    si no hay red, devolver diccionario vacio
    pedir a Lineas el nombre de la linea mas larga
    convertir esa linea a datos de presentacion
    devolver diccionario

Controlador.obtener_linea_mas_corta_presentacion():
    si no hay red, devolver diccionario vacio
    pedir a Lineas el nombre de la linea mas corta
    convertir esa linea a datos de presentacion
    devolver diccionario

Controlador.obtener_estacion_top_presentacion():
    obtener estaciones de presentacion
    si no hay, devolver diccionario vacio
    ordenar por mayor cantidad de lineas y nombre
    devolver primera

Controlador.consultar_lineas_de_estacion(nombre_estacion):
    si no hay red, devolver aviso
    intentar obtener lineas de estacion
    ordenar y formatear respuesta
    si no existe estacion, devolver error

Controlador.consultar_comparten_linea(est1, est2):
    si no hay red, devolver aviso
    comprobar si comparten linea
    si comparten, devolver lineas comunes
    si no, devolver mensaje negativo
    si alguna estacion no existe, devolver error

Controlador.consultar_es_circular(nombre_linea):
    si no hay red, devolver aviso
    comprobar circularidad
    devolver mensaje afirmativo o negativo
    si no existe linea, devolver error

Controlador.consultar_criticidad(nombre_linea):
    si no hay red, devolver aviso
    calcular criticidad
    explicar si aumenta componentes o no
    si no existe linea, devolver error

Controlador.consultar_quitar_linea(nombre_linea):
    si no hay red, devolver aviso
    crear red nueva sin las conexiones de la linea
    calcular conectividad, lineas, estaciones conservadas y componentes
    devolver informe indicando que la original no cambia

Controlador.consultar_camino_mas_corto(origen, destino):
    si no hay red, devolver aviso
    calcular ruta
    si no hay estaciones en ruta, devolver que no existe camino
    formatear paradas, transbordos, tiempo y camino
    si alguna estacion no existe, devolver error

Controlador.obtener_ruta_mas_corta(origen, destino):
    si no hay red, devolver diccionario vacio
    calcular ruta estructurada
    prepararla con ids y colores
    si hay error de estacion, devolver diccionario vacio

Controlador.obtener_ruta_por_direcciones(direccion_origen, direccion_destino):
    si no hay red, devolver error
    geocodificar origen y destino
    si falla geocodificacion, devolver error
    buscar estacion conocida mas cercana a cada direccion
    si faltan coordenadas, devolver error
    calcular ruta entre esas estaciones
    si no hay ruta, devolver error
    agregar metadatos de estaciones aproximadas
    devolver ruta

Controlador._estado_criticidad(indice):
    si indice > 0.7, devolver Critica
    si indice > 0.4, devolver Relevante
    si no, devolver Baja

Controlador._preparar_ruta_presentacion(ruta):
    si ruta esta vacia, devolver diccionario vacio
    copiar datos de ruta
    para cada paso:
        copiar paso
        agregar id, color y nombre visible de linea
    devolver ruta preparada

Controlador._crear_linea_presentacion(nombre):
    obtener estaciones y circularidad desde Lineas
    obtener estaciones visibles para no duplicar el cierre circular
    pedir a Lineas la cantidad real de estaciones
    agregar id, color, nombre visible y estado
    devolver diccionario de presentacion

Controlador._clave_estacion_presentacion(estacion):
    devolver nombre de estacion

Controlador._clave_estacion_top(estacion):
    devolver clave por cantidad descendente y nombre ascendente
```

### `interfaz/estilos.py`

```text
obtener_hoja_estilos_global():
    construir texto QSS usando constantes Colores y Fuentes
    definir estilos generales de ventanas, botones, tablas, formularios y labels
    devolver hoja de estilos completa
```

### `interfaz/componentes.py`

```text
IconosLovely.crear(nombre, color, tamano):
    crear pixmap transparente
    preparar QPainter con color y escala
    segun nombre, llamar al metodo de dibujo correspondiente
    cerrar painter
    devolver QIcon

IconosLovely.pixmap(nombre, color, tamano):
    crear icono
    devolver pixmap del tamano pedido

IconosLovely._punto(x, y, escala):
    devolver QPointF escalado

IconosLovely._dibujar_home(painter, escala):
    trazar tejado y cuerpo de casa

IconosLovely._dibujar_upload(painter, escala):
    trazar flecha vertical hacia arriba
    trazar linea inferior de carga

IconosLovely._dibujar_map(painter, escala):
    trazar contorno de mapa plegado
    trazar divisiones internas

IconosLovely._dibujar_branch(painter, escala):
    dibujar tres nodos
    unirlos con lineas de ramificacion

IconosLovely._dibujar_pin(painter, escala):
    construir path de marcador
    dibujar circulo central

IconosLovely._dibujar_search(painter, escala):
    dibujar lupa con circulo y mango

IconosLovely._dibujar_network(painter, escala):
    dibujar nodos rectangulares
    conectarlos como red jerarquica

IconosLovely._dibujar_file(painter, escala):
    dibujar hoja de archivo
    dibujar pliegue y lineas internas

IconosLovely._dibujar_check(painter, escala):
    dibujar circulo
    dibujar marca de verificacion

IconosLovely._dibujar_warning(painter, escala):
    dibujar triangulo de aviso
    dibujar signo interno

IconosLovely._dibujar_database(painter, escala):
    dibujar cilindro de base de datos con elipses y laterales

IconosLovely._dibujar_shield(painter, escala):
    dibujar escudo
    dibujar check interno

IconosLovely._dibujar_arrow(painter, escala):
    dibujar linea horizontal
    dibujar punta de flecha

IconosLovely._dibujar_moon(painter, escala):
    crear path curvo de luna
    dibujarlo en el painter

IconosLovely._dibujar_sun(painter, escala):
    dibujar circulo central
    dibujar rayos alrededor

IconosLovely._dibujar_star(painter, escala):
    dibujar poligono con forma de estrella

IconosLovely._dibujar_repeat(painter, escala):
    dibujar dos flechas curvas de repeticion

IconosLovely._dibujar_navigation(painter, escala):
    dibujar poligono de navegacion

IconosLovely._dibujar_zoom(painter, escala, con_mas):
    dibujar lupa
    dibujar signo menos
    si con_mas es True, dibujar linea vertical del mas

IconosLovely._dibujar_maximize(painter, escala):
    dibujar cuatro esquinas de expandir

TarjetaLovely.__init__():
    configurar QFrame como tarjeta blanca con borde y radio

TituloSeccion.__init__(titulo, subtitulo):
    crear layout vertical
    agregar titulo
    si hay subtitulo, agregarlo

LinePill.__init__(identificador, color):
    crear etiqueta centrada
    fijar tamano minimo
    aplicar color de fondo de la linea

StatusBadge.__init__(texto, tono):
    elegir color segun tono
    aplicar estilo de badge

TarjetaResumen.__init__(titulo, valor, detalle):
    crear tarjeta con titulo, valor y detalle
    guardar labels de valor y detalle para actualizarlos despues

TarjetaResumen.actualizar(valor, detalle):
    cambiar texto del valor
    cambiar texto del detalle

TarjetaResumen.actualizar_valor(valor):
    cambiar solo el texto del valor

BotonSidebar.__init__(texto, icono):
    crear boton checkable
    guardar icono
    aplicar estado inactivo inicial

BotonSidebar.marcar_activo(activo):
    marcar boton como activo o inactivo
    cambiar icono y estilo segun estado

PanelLateral.__init__():
    inicializar lista de botones
    construir interfaz lateral

PanelLateral._construir_ui():
    definir secciones
    crear cabecera, navegacion y pie
    crear un boton por seccion
    conectar cada boton a su manejador
    marcar la primera seccion

PanelLateral._crear_manejador_click(indice):
    devolver funcion manejador que marca seccion y emite senal

PanelLateral.marcar_seccion(indice_activo):
    recorrer botones
    activar solo el indice indicado

BarraSuperior.__init__():
    construir barra superior

BarraSuperior._construir_ui():
    crear estado de archivo, boton de carga y boton de tema
    conectar senales
    dejar estado inicial pendiente

BarraSuperior.actualizar_archivo(nombre_archivo, validado):
    mostrar nombre de archivo o sin cargar
    si validado, aplicar estado Validado
    si no, aplicar estado Pendiente

BarraSuperior.actualizar_tema(oscuro):
    cambiar icono entre sol y luna

HeroInicio.__init__():
    crear cabecera visual de inicio con titulo, subtitulo e insignia

PanelFlujo.__init__():
    crear tarjeta
    recorrer pasos del pipeline
    crear bloque visual por paso e insertar flechas intermedias

PanelAviso.__init__(titulo, texto):
    crear tarjeta de aviso
    agregar icono, titulo, texto y badges de estado

TablaEstilizada.__init__(columnas):
    crear tabla con numero de columnas
    definir cabeceras
    configurar comportamiento visual

TablaEstilizada._configurar():
    desactivar edicion y rejilla
    configurar seleccion por filas
    ajustar cabeceras y tamano

TablaEstilizada.rellenar(filas):
    borrar filas actuales
    insertar una fila por cada tupla recibida
    convertir valores a texto y agregarlos como items

PanelConsulta.__init__(titulo):
    crear tarjeta con titulo, zona de controles y cuadro de resultado

PanelConsulta.agregar_control(widget):
    agregar widget al layout de controles

PanelConsulta.mostrar_resultado(texto):
    escribir texto en el cuadro de resultado

PanelConsulta.limpiar_resultado():
    vaciar cuadro de resultado

BarraMensajes.__init__():
    crear barra inferior con mensaje inicial

BarraMensajes.mostrar_info(mensaje):
    llamar a _actualizar con color informativo

BarraMensajes.mostrar_exito(mensaje):
    llamar a _actualizar con color verde

BarraMensajes.mostrar_error(mensaje):
    llamar a _actualizar con color rojo

BarraMensajes._actualizar(mensaje, color):
    cambiar texto y color del mensaje

MapaEsquematico.__init__():
    crear escena grafica
    configurar zoom, arrastre, renderizado y estilo

MapaEsquematico.dibujar(datos_lineas, estaciones_compartidas, ruta):
    limpiar escena
    preparar conjuntos de transbordos, estaciones de ruta y aristas de ruta
    si no hay datos, mostrar mensaje vacio
    crear proyeccion de estaciones
    dibujar fondo, lineas y estaciones
    ajustar vista y nivel de detalle

MapaEsquematico.zoom_in/zoom_out/ajustar():
    cambiar escala o encuadre
    actualizar detalle visible

MapaEsquematico.wheelEvent(event):
    si rueda sube, acercar
    si baja, alejar
    aceptar evento

MapaEsquematico.resizeEvent(event):
    ejecutar resize original
    actualizar detalle visible

MapaEsquematico.mousePressEvent(event):
    detectar item bajo el cursor
    si contiene estacion, emitir senal y abrir Google Maps
    si no, delegar evento original

MapaEsquematico._actualizar_detalle_zoom():
    calcular nivel segun escala
    si no cambia nivel, terminar
    para cada estacion dibujada:
        decidir visibilidad de punto y texto

MapaEsquematico._debe_mostrar_punto(dato, nivel):
    mostrar siempre ruta y extremos
    segun nivel, mostrar transbordos, principales o estaciones alternas

MapaEsquematico._debe_mostrar_texto(dato, nivel):
    mostrar siempre ruta y extremos
    segun nivel, mostrar hitos, principales, transbordos o todo

MapaEsquematico._dibujar_fondo():
    pintar fondo blanco
    anadir textos de regiones y titulo

MapaEsquematico._dibujar_texto_region(texto, x, y, color, tamano):
    crear texto en escena con color, fuente, posicion y profundidad

MapaEsquematico._dibujar_lineas(datos_lineas, proyeccion, aristas_ruta):
    para cada linea:
        obtener estaciones visibles y segmentos
        si ambos extremos tienen posicion, dibujar segmento
        resaltar si pertenece a la ruta

MapaEsquematico._dibujar_estaciones(datos_lineas, proyeccion, compartidas, estaciones_ruta, ruta):
    obtener estaciones unicas
    identificar origen y destino de ruta
    para cada estacion con posicion:
        calcular si es transbordo, ruta o extremo
        dibujar estacion

MapaEsquematico._dibujar_segmento(x1, y1, x2, y2, color, resaltado, hay_ruta):
    configurar pen con grosor y opacidad
    agregar linea a la escena
    ajustar profundidad

MapaEsquematico._dibujar_estacion(...):
    elegir radio, borde y color segun tipo
    agregar punto clicable
    agregar texto abreviado
    guardar datos para controlar visibilidad por zoom

MapaEsquematico._dibujar_mensaje_vacio():
    agregar texto indicando que hay que cargar Excel

MapaEsquematico._crear_proyeccion(datos_lineas):
    crear diccionario de posiciones
    obtener anclas fijas
    para cada linea:
        obtener ruta esquematica
        proyectar estaciones sobre esa ruta
    aplicar anclas compartidas
    devolver proyeccion

MapaEsquematico._proyectar_linea_en_esquema(estaciones, puntos, anclas, proyeccion):
    si solo hay una estacion, ponerla en ancla o primer punto
    si hay varias:
        para cada estacion:
            usar ancla si existe
            si no existe posicion, interpolar en polilinea

MapaEsquematico._aplicar_anclas_compartidas(proyeccion, anclas):
    forzar posicion de estaciones ancladas ya proyectadas

MapaEsquematico._punto_en_polilinea(puntos, factor):
    si factor esta en extremos, devolver primer o ultimo punto
    calcular longitudes de tramos
    localizar tramo correspondiente al factor
    interpolar coordenada dentro del tramo
    devolver punto

MapaEsquematico._puntos_linea_esquematica(identificador):
    devolver lista de puntos predefinidos para la linea
    si no existe, devolver diagonal por defecto

MapaEsquematico._anclas_esquematicas():
    devolver coordenadas fijas de estaciones importantes

MapaEsquematico._completar_proyeccion_faltante(datos_lineas, proyeccion):
    para estaciones sin posicion:
        intentar interpolar con vecinos ya posicionados
        si no se puede, usar posicion fallback
        guardar posicion

MapaEsquematico._interpolar_posicion(estaciones, indice, proyeccion):
    buscar estacion anterior proyectada
    buscar estacion siguiente proyectada
    si existen ambas, interpolar entre ellas
    si solo existe una, desplazar desde ella
    si no existe ninguna, devolver None

MapaEsquematico._posicion_fallback(indice_linea, indice_estacion, total):
    calcular posicion distribuida por columnas y fila
    limitar al area del mapa
    devolver posicion

MapaEsquematico._limitar_posicion(x, y):
    ajustar x e y a los margenes permitidos
    devolver coordenada limitada

MapaEsquematico._leer_dato_linea(dato):
    si dato es diccionario, devolver campos de presentacion
    si no, calcular color e id desde nombre
    devolver nombre, estaciones, circular, color e id

MapaEsquematico._segmentos_visibles(estaciones, circular):
    crear pares consecutivos
    si es circular, agregar segmento ultima-primera
    devolver segmentos

MapaEsquematico._offset_linea(identificador, x1, y1, x2, y2):
    calcular vector perpendicular al segmento
    calcular desplazamiento segun indice de linea
    devolver offset

MapaEsquematico._indice_linea(identificador):
    convertir L, ML o R en indice numerico
    devolver indice por defecto si no se reconoce

MapaEsquematico._es_estacion_principal(estacion):
    devolver si estacion esta en conjunto de estaciones principales

MapaEsquematico._es_estacion_hito(estacion):
    devolver si estacion esta en conjunto de hitos

MapaEsquematico._estaciones_unicas(datos_lineas):
    recopilar estaciones visibles en un conjunto
    ordenar y devolver lista

MapaEsquematico._crear_set_compartidas(estaciones_compartidas):
    convertir lista de tuplas en conjunto de nombres de estacion

MapaEsquematico._crear_aristas_ruta(ruta):
    crear claves de aristas consecutivas de la ruta
    devolver conjunto

MapaEsquematico._clave_arista(estacion_a, estacion_b):
    ordenar nombres de estaciones
    unirlos con separador
    devolver clave estable

MapaEsquematico._abrir_google_maps(estacion):
    buscar coordenada conocida
    construir consulta por coordenadas o por texto
    abrir URL de Google Maps

MapaEsquematico._abreviar(texto):
    si texto mide hasta 20, devolverlo
    si no, devolver primeros 19 caracteres mas punto

PanelMapaLovely.__init__(mapa):
    guardar mapa
    construir contenedor

PanelMapaLovely._construir_ui():
    configurar fondo
    colocar mapa como hijo
    crear panel de controles y ayuda

PanelMapaLovely._crear_boton_control(icono, tooltip, accion):
    crear boton cuadrado
    asignar tooltip, icono y accion
    devolver boton

PanelMapaLovely._accion_zoom_in/_accion_zoom_out/_accion_ajustar():
    delegar en el mapa

PanelMapaLovely.resizeEvent(event):
    ajustar mapa al tamano del contenedor
    colocar controles y ayuda encima

GrafoRed.__init__():
    crear escena grafica
    configurar tamano, renderizado y estilo

GrafoRed.dibujar(datos_lineas, estaciones_compartidas):
    limpiar escena
    si no hay datos, mostrar mensaje
    obtener estaciones y posiciones circulares
    dibujar aristas por linea
    dibujar nodos y etiquetas
    ajustar vista

GrafoRed._leer_dato_linea(dato):
    si dato es diccionario, devolver nombre, estaciones y circularidad
    si no, devolver dato original

GrafoRed._obtener_estaciones(datos_lineas):
    recopilar estaciones visibles unicas
    ordenar y devolver

GrafoRed._calcular_posiciones(estaciones):
    distribuir estaciones alrededor de un circulo
    devolver diccionario estacion -> coordenada

GrafoRed._crear_set_compartidas(estaciones_compartidas):
    devolver conjunto con nombres de estaciones compartidas

GrafoRed._dibujar_arista(posiciones, estacion_a, estacion_b, color):
    si faltan posiciones, terminar
    dibujar linea entre ambas estaciones

GrafoRed._abreviar(texto):
    devolver texto completo si cabe
    si no, devolver version recortada
```

### `interfaz/ventana_principal.py`

```text
VentanaPrincipal.__init__():
    crear controlador y estado interno
    configurar ventana
    construir interfaz
    aplicar hoja de estilos
    intentar cargar Excel por defecto

VentanaPrincipal._configurar_ventana():
    definir titulo, tamano minimo y tamano inicial

VentanaPrincipal._construir_ui():
    crear layout raiz
    crear panel lateral y conectar navegacion
    crear barra superior y conectar acciones
    crear stack con todas las paginas
    crear barra de mensajes

VentanaPrincipal._crear_scroll():
    crear pagina con QScrollArea
    crear contenedor centrado de ancho fijo
    devolver pagina y layout interno

VentanaPrincipal._cambiar_seccion(indice):
    cambiar pagina del stack
    si es mapa, actualizar mapa
    si es analisis, actualizar analisis

VentanaPrincipal._crear_pagina_inicio():
    crear hero, tarjetas KPI, panel de flujo y aviso
    devolver pagina

VentanaPrincipal._crear_pagina_carga():
    crear zona para seleccionar Excel
    crear tabla de previsualizacion
    crear panel de validaciones
    devolver pagina

VentanaPrincipal._crear_pagina_mapa():
    crear mapa esquematico
    crear panel de ruta, detalle y leyenda
    devolver pagina

VentanaPrincipal._crear_panel_como_llegar():
    crear tarjeta de planificador
    crear tabs de modo estaciones/direcciones
    crear boton de calcular ruta
    devolver tarjeta

VentanaPrincipal._crear_formulario_ruta_estaciones():
    crear combos de origen y destino por estacion
    devolver widget

VentanaPrincipal._crear_formulario_ruta_direcciones():
    crear inputs de direccion origen y destino
    agregar texto informativo
    devolver widget

VentanaPrincipal._crear_panel_detalle_ruta():
    crear tarjeta donde se insertara el detalle de ruta
    devolver tarjeta

VentanaPrincipal._crear_panel_leyenda_lineas():
    crear tarjeta donde se insertara la leyenda
    devolver tarjeta

VentanaPrincipal._crear_label_formulario(texto):
    crear QLabel con estilo de etiqueta pequena
    devolverlo

VentanaPrincipal._crear_pagina_lineas():
    crear selector de lineas
    crear timeline de estaciones
    crear tabla resumen y bloque de metodos
    devolver pagina

VentanaPrincipal._crear_pagina_estaciones():
    crear buscador y tabla global de estaciones
    crear panel de estacion top
    crear panel de vecinos por linea
    devolver pagina

VentanaPrincipal._crear_pagina_consultas():
    crear consulta de estaciones que comparten linea
    crear tarjeta de estacion con mas lineas
    crear bloque de lineas circulares
    devolver pagina

VentanaPrincipal._crear_pagina_analisis():
    crear grafo
    crear acciones de conectividad, quitar linea y criticidad
    crear tabla de criticidad
    devolver pagina

VentanaPrincipal._crear_bloque_metodo(nombre, descripcion):
    crear bloque visual con nombre de metodo y descripcion
    devolver bloque

VentanaPrincipal._cargar_excel_por_defecto():
    buscar Excel en data
    si no existe, marcar archivo pendiente
    si existe, cargarlo con controlador
    si se cargo bien, actualizar toda la interfaz
    si fallo, mostrar error

VentanaPrincipal._buscar_excel_por_defecto():
    localizar carpeta data junto al proyecto
    buscar primer archivo Excel permitido
    devolver ruta o cadena vacia

VentanaPrincipal._accion_cargar_excel():
    abrir dialogo de seleccion
    si no hay ruta, terminar
    cargar Excel con controlador
    si hay datos, mostrar exito y actualizar todo
    si falla, limpiar estado y mostrar error

VentanaPrincipal._actualizar_estado_archivo(nombre_archivo, validado):
    actualizar barra superior
    actualizar texto del panel de carga

VentanaPrincipal._actualizar_todo():
    ejecutar todas las actualizaciones de inicio, combos, tablas, mapa y analisis

VentanaPrincipal._actualizar_inicio():
    obtener resumen
    si existe, actualizar tarjetas KPI

VentanaPrincipal._actualizar_combos():
    obtener estaciones y lineas
    rellenar combos de estaciones
    seleccionar valores iniciales
    rellenar combo de lineas de analisis

VentanaPrincipal._actualizar_tabla_dashboard():
    convertir lineas de presentacion en filas
    rellenar tabla del dashboard

VentanaPrincipal._actualizar_selector_lineas():
    vaciar botones anteriores
    crear boton por cada linea
    seleccionar primera si no habia actual
    marcar boton activo

VentanaPrincipal._actualizar_vista_linea_actual():
    obtener linea activa
    actualizar texto de estado
    vaciar timeline
    crear fila por estacion visible
    si es circular, agregar cierre del ciclo

VentanaPrincipal._actualizar_tabla_lineas_resumen():
    convertir lineas en filas de resumen
    rellenar tabla

VentanaPrincipal._actualizar_tabla_estaciones_global():
    obtener datos completos de estaciones
    rellenar tabla
    seleccionar estacion actual si esta visible

VentanaPrincipal._actualizar_panes_estaciones():
    obtener estacion top
    actualizar nombre, detalle y pills
    actualizar detalle de estacion seleccionada

VentanaPrincipal._actualizar_pagina_consultas():
    actualizar estacion top
    actualizar lineas circulares
    recalcular consulta de comparten linea

VentanaPrincipal._actualizar_ruta_mapa_inicial():
    leer origen y destino actuales
    si faltan, limpiar ruta
    si existen, calcular ruta y detalle

VentanaPrincipal._actualizar_leyenda_lineas():
    vaciar leyenda
    crear filas de leyenda por linea
    agregar simbolos de estacion y transbordo

VentanaPrincipal._actualizar_mapa():
    obtener datos de mapa y estaciones compartidas
    pedir al mapa que dibuje con la ruta actual

VentanaPrincipal._actualizar_analisis():
    obtener resumen
    si no hay datos, terminar
    redibujar grafo
    actualizar estado de conectividad
    rellenar tabla de criticidad
    mostrar alerta de linea mas critica

VentanaPrincipal._accion_comprobar_conectividad():
    obtener resumen y componentes
    redibujar grafo
    formatear resultado de conectividad
    mostrar mensaje informativo

VentanaPrincipal._accion_simular_quitar_linea():
    leer linea seleccionada
    si no hay linea, mostrar aviso
    consultar simulacion sin modificar red
    redibujar grafo sin esa linea
    mostrar aviso de simulacion

VentanaPrincipal._accion_calcular_criticidad():
    actualizar analisis
    mostrar mensaje de exito

VentanaPrincipal._datos_mapa_sin_linea(linea_excluida):
    obtener todas las lineas
    devolver lineas sin la excluida
    agregar estaciones de la linea excluida como nodos sin aristas

VentanaPrincipal._formatear_componentes(componentes):
    si no hay componentes, devolver aviso
    mostrar como maximo cuatro componentes
    recortar estaciones largas dentro de cada componente
    devolver texto

VentanaPrincipal._crear_manejador_linea(nombre_linea):
    devolver funcion que cambia linea activa, marca boton y actualiza vista

VentanaPrincipal._marcar_boton_linea():
    recorrer botones de linea
    aplicar estilo activo al seleccionado
    aplicar estilo normal al resto

VentanaPrincipal._accion_filtrar_estaciones(texto):
    si texto esta vacio, restaurar tabla completa
    si no, filtrar por nombre de estacion o lineas
    rellenar tabla filtrada

VentanaPrincipal._accion_seleccionar_estacion_tabla(fila, columna):
    leer estacion de la fila
    establecerla como estacion actual

VentanaPrincipal._accion_cambiar_estacion_vecinos(estacion):
    limpiar texto
    si existe, establecer estacion actual desde combo

VentanaPrincipal._seleccionar_estacion_vecinos_inicial():
    obtener estaciones
    elegir estacion actual, Sol o primera disponible
    establecer seleccion inicial

VentanaPrincipal._establecer_estacion_vecinos(estacion, sincronizar_combo, sincronizar_tabla):
    guardar estacion actual
    si procede, sincronizar combo
    si procede, sincronizar tabla
    actualizar detalle de estacion

VentanaPrincipal._actualizar_detalle_estacion_seleccionada():
    limpiar layouts
    determinar estacion actual
    obtener detalle
    mostrar nombre, tipo y lineas
    obtener vecinos por linea
    crear bloque visual por vecino

VentanaPrincipal._obtener_detalle_estacion(estacion):
    buscar estacion en datos de presentacion
    devolver detalle o diccionario vacio

VentanaPrincipal._seleccionar_fila_estacion_visible(estacion):
    limpiar seleccion de tabla
    buscar fila con esa estacion
    seleccionar fila si aparece

VentanaPrincipal._accion_modo_estaciones():
    aplicar modo de ruta por estaciones

VentanaPrincipal._accion_modo_direcciones():
    aplicar modo de ruta por direcciones

VentanaPrincipal._aplicar_modo_ruta(indice):
    cambiar pagina del stack de modo
    marcar botones activo/inactivo
    aplicar estilos

VentanaPrincipal._estilizar_boton_modo(boton, activo):
    aplicar estilo de boton activo o inactivo

VentanaPrincipal._accion_calcular_ruta_mapa():
    si modo estaciones, calcular ruta por combos
    si modo direcciones, geocodificar y calcular ruta
    actualizar detalle y mapa
    mostrar exito o error

VentanaPrincipal._accion_zoom_in():
    acercar mapa

VentanaPrincipal._accion_zoom_out():
    alejar mapa

VentanaPrincipal._accion_ajustar_mapa():
    ajustar mapa completo a la vista

VentanaPrincipal._accion_consulta_comparten():
    leer dos estaciones
    limpiar lineas comunes anteriores
    calcular interseccion de lineas
    si hay comunes, mostrar exito y pills
    si no, mostrar mensaje negativo

VentanaPrincipal._accion_cambiar_tema():
    alternar bandera de tema oscuro
    actualizar icono
    mostrar mensaje informativo

VentanaPrincipal._crear_fila_timeline(numero, estacion, total, color):
    crear fila con marcador numerico
    agregar nombre de estacion y posicion
    devolver fila

VentanaPrincipal._crear_bloque_vecino(vecino):
    crear bloque con LinePill, estacion, anterior y siguiente
    devolver bloque

VentanaPrincipal._crear_bloque_circular(linea):
    crear bloque de linea circular con icono, pill, detalle y badge
    devolver bloque

VentanaPrincipal._crear_fila_leyenda(linea):
    crear fila con LinePill y numero de estaciones
    devolver widget

VentanaPrincipal._actualizar_detalle_ruta(ruta):
    vaciar detalle anterior
    si no hay ruta, mostrar aviso
    si hay error, mostrar error
    si hay metadatos de direcciones, mostrarlos
    agregar KPIs
    crear bloque por paso y avisos de transbordo
    agregar formula de tiempo

VentanaPrincipal._crear_kpis_ruta(ruta):
    crear grid con paradas, transbordos y tiempo
    devolver layout

VentanaPrincipal._crear_bloque_paso_ruta(paso):
    crear bloque visual de un tramo
    mostrar linea, paradas, origen, intermedias y destino
    devolver bloque

VentanaPrincipal._seleccionar_si_existe(combo, texto):
    buscar texto en combo
    si existe, seleccionarlo

VentanaPrincipal._seleccionar_destino_mapa():
    intentar seleccionar aeropuerto o Tribunal como destino
    si no existe ninguno, seleccionar ultimo elemento disponible

VentanaPrincipal._vaciar_layout(layout):
    mientras haya elementos:
        sacar elemento
        si es widget, eliminarlo
        si es sublayout, vaciarlo recursivamente
```

### `dominio/excepciones.py`

```text
InformacionInsuficienteError:
    excepcion para reconstruccion imposible por falta de vecinos

LineaNoExistenteError:
    excepcion para consultas sobre lineas inexistentes

EstacionNoExistenteError:
    excepcion para consultas sobre estaciones inexistentes

ExcelVacioError:
    excepcion para Excel sin datos validos

ConteoInconsistenteError:
    excepcion para conteos declarados distintos a los detectados

FilaInvalidaError:
    excepcion para filas de Excel con formato incorrecto

FormatoExcelNoSoportadoError:
    excepcion para archivos que no son Excel soportado
```

## Licencia

Proyecto académico — Boletín 8.
