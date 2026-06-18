# ============================================================================
# controlador.py - Capa intermedia entre la interfaz y el dominio
# ============================================================================

from infraestructura.lector_excel import LectorExcelMetro
from dominio.red_metro import RedMetro
from aplicacion.catalogo_lovely import CatalogoLovelyMetro
from aplicacion.geocodificacion import ServicioGeocodificacionMadrid
from dominio.excepciones import (
    LineaNoExistenteError,
    EstacionNoExistenteError,
    ExcelVacioError,
    ConteoInconsistenteError,
    FilaInvalidaError,
    FormatoExcelNoSoportadoError,
)


class Controlador:
    """
    Coordina la interfaz grafica con el dominio.

    La UI pide datos ya preparados para presentar, mientras el controlador
    captura errores y mantiene encapsulado el modelo RedMetro.
    """

    def __init__(self):
        self._red = None
        self._ruta_excel = None
        self._lector = LectorExcelMetro()
        self._geocodificador = ServicioGeocodificacionMadrid()

    # ------------------------------------------------------------------ #
    #  Carga de datos
    # ------------------------------------------------------------------ #

    def cargar_excel(self, ruta: str) -> str:
        """Carga un archivo Excel y crea la RedMetro."""
        try:
            lineas = self._lector.leer(ruta)
            self._red = RedMetro(lineas)
            self._ruta_excel = ruta
            resumen = self.obtener_resumen()
            return (
                "Archivo cargado correctamente.\n"
                f"{resumen['num_lineas']} lineas y "
                f"{resumen['num_estaciones']} estaciones."
            )
        except FileNotFoundError as error:
            return f"Error: {error}"
        except FormatoExcelNoSoportadoError as error:
            return f"Formato no soportado: {error}"
        except ExcelVacioError as error:
            return f"Excel vacio: {error}"
        except ConteoInconsistenteError as error:
            return f"Conteo inconsistente:\n{error}"
        except FilaInvalidaError as error:
            return f"Fila invalida: {error}"
        except Exception as error:
            return f"Error inesperado al cargar: {error}"

    def hay_datos_cargados(self) -> bool:
        return self._red is not None

    def obtener_ruta_cargada(self) -> str:
        if self._ruta_excel:
            return self._ruta_excel
        return ""

    # ------------------------------------------------------------------ #
    #  Consultas generales
    # ------------------------------------------------------------------ #

    def obtener_resumen(self) -> dict:
        """Devuelve metricas principales de la red."""
        if self._red is None:
            return {}

        top_estaciones = self._red.estaciones_con_mas_lineas()
        max_lineas = self._red.estaciones.max_lineas_por_estacion()
        componentes = self._red.numero_componentes()
        compartidas = self._red.estaciones_compartidas()

        return {
            "num_lineas": self._red.lineas.numero_lineas(),
            "num_estaciones": self._red.estaciones.numero_estaciones(),
            "num_estaciones_compartidas": len(compartidas),
            "estaciones_top": top_estaciones,
            "max_lineas_estacion": max_lineas,
            "es_conexo": self._red.es_conexo(),
            "componentes": componentes,
        }

    def obtener_nombres_lineas(self) -> list:
        if self._red is None:
            return []
        nombres = self._red.lineas.nombres_lineas()
        nombres.sort(key=CatalogoLovelyMetro.orden_linea)
        return nombres

    def obtener_nombres_estaciones(self) -> list:
        if self._red is None:
            return []
        return self._red.estaciones.nombres_estaciones()

    def obtener_estaciones_de_linea(self, nombre_linea: str) -> list:
        if self._red is None:
            return []
        try:
            return self._red.lineas.obtener_estaciones(nombre_linea)
        except LineaNoExistenteError:
            return []

    def obtener_datos_tabla_lineas(self) -> list:
        """Retorna list[(nombre_linea, num_estaciones, es_circular)]."""
        if self._red is None:
            return []

        resultado = []
        for nombre in self.obtener_nombres_lineas():
            estaciones = self._red.lineas.obtener_estaciones(nombre)
            circular = self._red.lineas.es_circular(nombre)
            if circular:
                cantidad = len(estaciones) - 1
            else:
                cantidad = len(estaciones)
            resultado.append((nombre, cantidad, circular))
        return resultado

    def obtener_lineas_presentacion(self) -> list:
        """Devuelve lineas preparadas con el formato visual de Lovely."""
        if self._red is None:
            return []

        resultado = []
        for nombre in self.obtener_nombres_lineas():
            resultado.append(self._crear_linea_presentacion(nombre))
        return resultado

    def obtener_lineas_de_estacion(self, nombre_estacion: str) -> set:
        if self._red is None:
            return set()
        return self._red.lineas_de_estacion(nombre_estacion)

    def obtener_datos_estaciones(self) -> list:
        """Retorna list[(estacion, texto_lineas, num_lineas, transbordo)]."""
        if self._red is None:
            return []

        resultado = []
        estaciones = self._red.estaciones.nombres_estaciones()
        for estacion in estaciones:
            lineas = list(self._red.lineas_de_estacion(estacion))
            lineas.sort(key=CatalogoLovelyMetro.orden_linea)
            ids = []
            for linea in lineas:
                ids.append(CatalogoLovelyMetro.id_linea(linea))
            transbordo = "Si" if len(lineas) > 1 else "No"
            resultado.append((estacion, "  ".join(ids), str(len(lineas)), transbordo))
        return resultado

    def obtener_estaciones_presentacion(self) -> list:
        if self._red is None:
            return []

        resultado = []
        estaciones = self._red.estaciones.nombres_estaciones()
        for estacion in estaciones:
            lineas = list(self._red.lineas_de_estacion(estacion))
            lineas.sort(key=CatalogoLovelyMetro.orden_linea)
            ids = []
            colores = []
            for linea in lineas:
                ids.append(CatalogoLovelyMetro.id_linea(linea))
                colores.append(CatalogoLovelyMetro.color_linea(linea))
            resultado.append({
                "nombre": estacion,
                "lineas": lineas,
                "ids": ids,
                "colores": colores,
                "cantidad": len(lineas),
                "transbordo": len(lineas) > 1,
            })
        resultado.sort(key=self._clave_estacion_presentacion)
        return resultado

    def obtener_datos_mapa(self, filtro_linea: str = "") -> list:
        """Devuelve lineas con estaciones para el mapa esquematico."""
        if self._red is None:
            return []

        resultado = []
        nombres = self.obtener_nombres_lineas()
        for nombre in nombres:
            if filtro_linea and filtro_linea != "Todas" and nombre != filtro_linea:
                continue
            estaciones = self._red.lineas.obtener_estaciones(nombre)
            circular = self._red.lineas.es_circular(nombre)
            resultado.append((nombre, estaciones, circular))
        return resultado

    def obtener_mapa_presentacion(self, filtro_linea: str = "") -> list:
        if self._red is None:
            return []

        resultado = []
        for linea in self.obtener_lineas_presentacion():
            if (
                filtro_linea
                and filtro_linea != "Todas"
                and filtro_linea != linea["nombre_original"]
            ):
                continue
            resultado.append(linea)
        return resultado

    def obtener_criticidades(self) -> list:
        if self._red is None:
            return []

        resultado = []
        criticidades = self._red.criticidades_lineas()
        maximo = 0.0
        for nombre, valor in criticidades:
            if valor > maximo:
                maximo = valor

        for nombre, valor in criticidades:
            estaciones = self._red.lineas.obtener_estaciones(nombre)
            circular = self._red.lineas.es_circular(nombre)
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            componentes_tras_eliminar = self._red.quitar_linea(nombre).numero_componentes()
            if maximo > 0:
                indice = valor / maximo
            else:
                indice = 0.0
            estado = self._estado_criticidad(indice)
            resultado.append({
                "linea": nombre,
                "criticidad": valor,
                "componentes": componentes_tras_eliminar,
                "afectadas": len(visibles),
                "indice": indice,
                "estado": estado,
            })

        return resultado

    def obtener_componentes(self) -> list:
        if self._red is None:
            return []
        return self._red.componentes_conexas()

    def obtener_estaciones_compartidas(self) -> list:
        if self._red is None:
            return []
        return self._red.estaciones_compartidas()

    def obtener_vecinos_estacion(self, estacion: str, limite: int = 0) -> list:
        """Devuelve vecinos anterior/siguiente de una estacion por linea."""
        if self._red is None:
            return []

        resultado = []
        for nombre_linea in self.obtener_nombres_lineas():
            estaciones = self._red.lineas.obtener_estaciones(nombre_linea)
            circular = self._red.lineas.es_circular(nombre_linea)
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            if estacion not in visibles:
                continue

            indice = visibles.index(estacion)
            anterior = ""
            siguiente = ""
            if circular and len(visibles) > 1:
                anterior = visibles[(indice - 1) % len(visibles)]
                siguiente = visibles[(indice + 1) % len(visibles)]
            else:
                if indice > 0:
                    anterior = visibles[indice - 1]
                if indice < len(visibles) - 1:
                    siguiente = visibles[indice + 1]

            resultado.append({
                "linea": nombre_linea,
                "id": CatalogoLovelyMetro.id_linea(nombre_linea),
                "color": CatalogoLovelyMetro.color_linea(nombre_linea),
                "estacion": estacion,
                "anterior": anterior,
                "siguiente": siguiente,
            })

            if limite > 0 and len(resultado) >= limite:
                return resultado
        return resultado

    def obtener_lineas_circulares_presentacion(self) -> list:
        resultado = []
        for linea in self.obtener_lineas_presentacion():
            if linea["circular"]:
                resultado.append(linea)
        return resultado

    def obtener_linea_mas_larga_presentacion(self) -> dict:
        if self._red is None:
            return {}

        nombre = self._red.lineas.linea_mas_larga()
        if not nombre:
            return {}
        return self._crear_linea_presentacion(nombre)

    def obtener_linea_mas_corta_presentacion(self) -> dict:
        if self._red is None:
            return {}

        nombre = self._red.lineas.linea_mas_corta()
        if not nombre:
            return {}
        return self._crear_linea_presentacion(nombre)

    def obtener_estacion_top_presentacion(self) -> dict:
        estaciones = self.obtener_estaciones_presentacion()
        if not estaciones:
            return {}
        estaciones.sort(key=self._clave_estacion_top)
        return estaciones[0]

    # ------------------------------------------------------------------ #
    #  Consultas especificas
    # ------------------------------------------------------------------ #

    def consultar_lineas_de_estacion(self, nombre_estacion: str) -> str:
        if self._red is None:
            return "No hay datos cargados."
        try:
            lineas = self._red.lineas_de_estacion(nombre_estacion)
            lista_ordenada = list(lineas)
            lista_ordenada.sort()
            texto_lineas = ", ".join(lista_ordenada)
            return (
                f"La estacion '{nombre_estacion}' pertenece a "
                f"{len(lineas)} linea(s):\n{texto_lineas}"
            )
        except EstacionNoExistenteError as error:
            return str(error)

    def consultar_comparten_linea(self, est1: str, est2: str) -> str:
        if self._red is None:
            return "No hay datos cargados."
        try:
            comparten = self._red.comparten_linea(est1, est2)
            if comparten:
                comunes = self._red.lineas_comunes(est1, est2)
                texto = ", ".join(comunes)
                return f"Si comparten linea.\nLineas comunes: {texto}"
            return (
                "No comparten ninguna linea.\n"
                f"'{est1}' y '{est2}' estan en lineas distintas."
            )
        except EstacionNoExistenteError as error:
            return str(error)

    def consultar_es_circular(self, nombre_linea: str) -> str:
        if self._red is None:
            return "No hay datos cargados."
        try:
            circular = self._red.es_circular(nombre_linea)
            if circular:
                return f"La linea '{nombre_linea}' ES circular."
            return f"La linea '{nombre_linea}' NO es circular."
        except LineaNoExistenteError as error:
            return str(error)

    def consultar_criticidad(self, nombre_linea: str) -> str:
        if self._red is None:
            return "No hay datos cargados."
        try:
            valor = self._red.criticidad_linea(nombre_linea)
            if valor == 0:
                return (
                    f"Criticidad de '{nombre_linea}': {valor:.0f}\n"
                    "La red sigue igual de conexa sin esta linea."
                )
            return (
                f"Criticidad de '{nombre_linea}': {valor:.0f}\n"
                f"Eliminarla crea {valor:.0f} componente(s) adicional(es)."
            )
        except LineaNoExistenteError as error:
            return str(error)

    def consultar_quitar_linea(self, nombre_linea: str) -> str:
        if self._red is None:
            return "No hay datos cargados."
        try:
            red_nueva = self._red.quitar_linea(nombre_linea)
            estado = "conexa" if red_nueva.es_conexo() else "NO conexa"
            original_estaciones = self._red.estaciones.numero_estaciones()
            nuevas_estaciones = red_nueva.estaciones.numero_estaciones()
            componentes = red_nueva.numero_componentes()

            return (
                f"Red tras eliminar '{nombre_linea}':\n"
                f"Lineas: {red_nueva.lineas.numero_lineas()}\n"
                f"Estaciones: {nuevas_estaciones} de {original_estaciones} conservadas\n"
                f"Componentes: {componentes}\n"
                f"Conectividad: {estado}\n\n"
                "Solo se eliminan conexiones de esa linea. "
                "La red original no ha sido modificada."
            )
        except LineaNoExistenteError as error:
            return str(error)

    def consultar_camino_mas_corto(self, origen: str, destino: str) -> str:
        if self._red is None:
            return "No hay datos cargados."
        try:
            ruta = self._red.ruta_mas_corta(origen, destino)
            if not ruta["estaciones"]:
                return f"No existe camino entre '{origen}' y '{destino}'."
            texto_camino = " -> ".join(ruta["estaciones"])
            return (
                f"Camino mas corto: {ruta['paradas']} parada(s), "
                f"{ruta['transbordos']} transbordo(s), "
                f"{ruta['tiempo_estimado']} min aprox.\n{texto_camino}"
            )
        except EstacionNoExistenteError as error:
            return str(error)

    def obtener_ruta_mas_corta(self, origen: str, destino: str) -> dict:
        """Devuelve la ruta estructurada para mapa y consultas."""
        if self._red is None:
            return {}
        try:
            ruta = self._red.ruta_mas_corta(origen, destino)
            return self._preparar_ruta_presentacion(ruta)
        except EstacionNoExistenteError:
            return {}

    def obtener_ruta_por_direcciones(self, direccion_origen: str, direccion_destino: str) -> dict:
        """Calcula ruta usando OpenStreetMap para aproximar estaciones."""
        if self._red is None:
            return {"error": "No hay datos cargados."}

        try:
            geo_origen = self._geocodificador.geocodificar(direccion_origen)
            geo_destino = self._geocodificador.geocodificar(direccion_destino)
        except Exception:
            return {"error": "Error al consultar el geocodificador."}

        if not geo_origen or not geo_destino:
            return {"error": "No se pudo localizar alguna direccion."}

        estaciones = self.obtener_nombres_estaciones()
        estacion_origen = self._geocodificador.estacion_mas_cercana(
            geo_origen["lat"], geo_origen["lon"], estaciones
        )
        estacion_destino = self._geocodificador.estacion_mas_cercana(
            geo_destino["lat"], geo_destino["lon"], estaciones
        )

        if not estacion_origen or not estacion_destino:
            return {"error": "No hay coordenadas suficientes para esa direccion."}

        ruta = self.obtener_ruta_mas_corta(
            estacion_origen["nombre"], estacion_destino["nombre"]
        )
        if not ruta or not ruta.get("estaciones"):
            return {"error": "No hay ruta posible entre esas estaciones."}

        ruta["meta"] = {
            "origen_estacion": estacion_origen["nombre"],
            "destino_estacion": estacion_destino["nombre"],
            "origen_km": estacion_origen["km"],
            "destino_km": estacion_destino["km"],
        }
        return ruta

    def _estado_criticidad(self, indice: float) -> str:
        """Clasifica criticidad como en Lovable."""
        if indice > 0.7:
            return "Critica"
        if indice > 0.4:
            return "Relevante"
        return "Baja"

    def _preparar_ruta_presentacion(self, ruta: dict) -> dict:
        if not ruta:
            return {}

        preparada = {}
        for clave in ruta:
            preparada[clave] = ruta[clave]

        pasos = []
        for paso in ruta.get("pasos", []):
            linea = paso["linea"]
            nuevo = {}
            for clave in paso:
                nuevo[clave] = paso[clave]
            nuevo["id"] = CatalogoLovelyMetro.id_linea(linea)
            nuevo["color"] = CatalogoLovelyMetro.color_linea(linea)
            nuevo["nombre_linea"] = CatalogoLovelyMetro.nombre_visible_linea(
                linea, self._red.lineas.obtener_estaciones(linea),
                self._red.lineas.es_circular(linea)
            )
            pasos.append(nuevo)
        preparada["pasos"] = pasos
        return preparada

    def _crear_linea_presentacion(self, nombre: str) -> dict:
        estaciones = self._red.lineas.obtener_estaciones(nombre)
        circular = self._red.lineas.es_circular(nombre)
        visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
        cantidad = self._red.lineas.numero_estaciones_de_linea(nombre)

        return {
            "nombre_original": nombre,
            "id": CatalogoLovelyMetro.id_linea(nombre),
            "nombre": CatalogoLovelyMetro.nombre_visible_linea(
                nombre, estaciones, circular
            ),
            "color": CatalogoLovelyMetro.color_linea(nombre),
            "estaciones": visibles,
            "cantidad": cantidad,
            "circular": circular,
            "estado": "validado",
            "declarado": cantidad,
        }

    def _clave_estacion_presentacion(self, estacion: dict):
        return estacion["nombre"]

    def _clave_estacion_top(self, estacion: dict):
        return (-estacion["cantidad"], estacion["nombre"])
