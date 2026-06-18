# ============================================================================
# lineas.py - Vista de la red de metro organizada por lineas
# ============================================================================

from dominio.estacion import Estacion
from dominio.linea import Linea
from dominio.excepciones import LineaNoExistenteError


class Lineas:
    """Representa la red como linea -> lista ordenada de estaciones.

    El estado principal exigido por el Boletin 9 es grafo_lineas:
    dict[Linea, list[Estacion]].

    Para no romper el proyecto anterior, el constructor tambien acepta el
    formato antiguo dict[str, list[str]] y mantiene la propiedad datos.
    """

    def __init__(self, datos: dict = None):
        self._grafo_lineas = {}
        self._lineas_por_nombre = {}
        self._estaciones_por_nombre = {}

        if datos is None:
            return

        if self._usa_formato_nuevo(datos):
            self._cargar_grafo_lineas(datos)
        else:
            self._cargar_datos_compatibles(datos)

    # ------------------------------------------------------------------ #
    #  Propiedades
    # ------------------------------------------------------------------ #

    @property
    def grafo_lineas(self) -> dict:
        copia = {}
        for linea, estaciones in self._grafo_lineas.items():
            copia[linea] = list(estaciones)
        return copia

    @property
    def datos(self) -> dict:
        """Vista compatible: dict[str, list[str]]."""
        copia = {}
        for linea in self._lineas_ordenadas():
            estaciones = self._nombres_estaciones_con_cierre(linea)
            copia[linea.nombre] = estaciones
        return copia

    # ------------------------------------------------------------------ #
    #  Conversion a Estaciones
    # ------------------------------------------------------------------ #

    def to_estaciones(self):
        from dominio.estaciones import Estaciones

        grafo_estaciones = {}
        vecinos_por_linea = {}

        for linea in self._lineas_ordenadas():
            estaciones = self._grafo_lineas[linea]
            vecinos_por_linea[linea.nombre] = {}
            cantidad = len(estaciones)

            for indice in range(cantidad):
                estacion = estaciones[indice]
                if estacion not in grafo_estaciones:
                    grafo_estaciones[estacion] = {}
                grafo_estaciones[estacion][linea] = indice

                anterior = self._estacion_anterior(linea, estaciones, indice)
                siguiente = self._estacion_siguiente(linea, estaciones, indice)
                vecinos_por_linea[linea.nombre][estacion.nombre] = (
                    self._nombre_o_none(anterior),
                    self._nombre_o_none(siguiente),
                )

        return Estaciones(grafo_estaciones, vecinos_por_linea)

    def a_estaciones(self):
        return self.to_estaciones()

    # ------------------------------------------------------------------ #
    #  Consultas
    # ------------------------------------------------------------------ #

    def es_circular(self, nombre_linea) -> bool:
        linea = self._obtener_linea(nombre_linea)
        return linea.escircular

    def obtener_estaciones(self, nombre_linea) -> list:
        linea = self._obtener_linea(nombre_linea)
        return self._nombres_estaciones_con_cierre(linea)

    def obtener_objetos_estacion(self, nombre_linea) -> list:
        linea = self._obtener_linea(nombre_linea)
        return list(self._grafo_lineas[linea])

    def obtener_linea(self, nombre_linea) -> Linea:
        return self._obtener_linea(nombre_linea)

    def nombres_lineas(self) -> list:
        nombres = []
        for linea in self._grafo_lineas:
            nombres.append(linea.nombre)
        nombres.sort()
        return nombres

    def numero_lineas(self) -> int:
        return len(self._grafo_lineas)

    def numero_estaciones_de_linea(self, nombre_linea) -> int:
        linea = self._obtener_linea(nombre_linea)
        return len(self._grafo_lineas[linea])

    def numero_estaciones_unicas(self) -> int:
        return len(self._estaciones_por_nombre)

    def lineas_con_mas_paradas(self) -> list:
        if not self._grafo_lineas:
            return []

        maximo = 0
        for linea in self._grafo_lineas:
            cantidad = self.numero_estaciones_de_linea(linea)
            if cantidad > maximo:
                maximo = cantidad

        resultado = []
        for linea in self._grafo_lineas:
            if self.numero_estaciones_de_linea(linea) == maximo:
                resultado.append(linea.nombre)
        resultado.sort()
        return resultado

    def linea_mas_larga(self) -> str:
        """Compatibilidad: devuelve la linea con mas paradas."""
        lineas = self.lineas_con_mas_paradas()
        if not lineas:
            return ""
        return lineas[0]

    def linea_mas_corta(self) -> str:
        if not self._grafo_lineas:
            return ""

        nombres = self.nombres_lineas()
        menor = nombres[0]
        for nombre in nombres:
            cantidad_actual = self.numero_estaciones_de_linea(nombre)
            cantidad_menor = self.numero_estaciones_de_linea(menor)
            if cantidad_actual < cantidad_menor:
                menor = nombre
        return menor

    def longitud_total_linea(self, nombre_linea) -> float:
        linea = self._obtener_linea(nombre_linea)
        estaciones = self._grafo_lineas[linea]
        total = 0.0

        for indice in range(len(estaciones) - 1):
            total += estaciones[indice].distancia_km(estaciones[indice + 1])

        if linea.escircular and len(estaciones) > 1:
            total += estaciones[-1].distancia_km(estaciones[0])

        return total

    def linea_mas_larga_por_longitud(self) -> str:
        if not self._grafo_lineas:
            return ""

        nombres = self.nombres_lineas()
        mayor = nombres[0]
        for nombre in nombres:
            longitud_actual = self.longitud_total_linea(nombre)
            longitud_mayor = self.longitud_total_linea(mayor)
            if longitud_actual > longitud_mayor:
                mayor = nombre
        return mayor

    def linea_mas_larga_km(self) -> str:
        return self.linea_mas_larga_por_longitud()

    def estaciones_en_misma_linea(self, estacion_1, estacion_2) -> bool:
        nombre_1 = self._nombre_estacion(estacion_1)
        nombre_2 = self._nombre_estacion(estacion_2)

        for linea in self._grafo_lineas:
            nombres = []
            for estacion in self._grafo_lineas[linea]:
                nombres.append(estacion.nombre)
            if nombre_1 in nombres and nombre_2 in nombres:
                return True
        return False

    # ------------------------------------------------------------------ #
    #  Eliminacion no destructiva
    # ------------------------------------------------------------------ #

    def sin_linea(self, nombre_linea):
        linea_eliminada = self._obtener_linea(nombre_linea)
        nuevos_datos = {}

        for linea, estaciones in self._grafo_lineas.items():
            if linea != linea_eliminada:
                nuevos_datos[Linea(linea.nombre, linea.escircular)] = list(estaciones)

        return Lineas(nuevos_datos)

    def eliminar_linea(self, nombre_linea):
        return self.sin_linea(nombre_linea)

    # ------------------------------------------------------------------ #
    #  Igualdad logica
    # ------------------------------------------------------------------ #

    def equals(self, otro) -> bool:
        return self == otro

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, Lineas):
            return False
        return self._estructura_comparable() == otro._estructura_comparable()

    def __repr__(self) -> str:
        return f"Lineas({len(self._grafo_lineas)} lineas)"

    # ------------------------------------------------------------------ #
    #  Carga interna
    # ------------------------------------------------------------------ #

    def _usa_formato_nuevo(self, datos: dict) -> bool:
        for clave in datos:
            if isinstance(clave, Linea):
                return True
            return False
        return False

    def _cargar_grafo_lineas(self, grafo_lineas: dict):
        for linea_original, estaciones_originales in grafo_lineas.items():
            estaciones = self._normalizar_lista_estaciones(estaciones_originales)
            circular = self._debe_ser_circular(linea_original, estaciones)
            estaciones = self._quitar_cierre_si_repetido(estaciones, circular)
            linea = self._registrar_linea(linea_original.nombre, circular)
            self._grafo_lineas[linea] = estaciones

    def _cargar_datos_compatibles(self, datos: dict):
        for nombre_linea, estaciones_originales in datos.items():
            estaciones = self._normalizar_lista_estaciones(estaciones_originales)
            circular = self._lista_cierra_ciclo(estaciones)
            estaciones = self._quitar_cierre_si_repetido(estaciones, circular)
            linea = self._registrar_linea(nombre_linea, circular)
            self._grafo_lineas[linea] = estaciones

    def _normalizar_lista_estaciones(self, estaciones_originales) -> list:
        estaciones = []
        for estacion_original in estaciones_originales:
            estacion = self._registrar_estacion(estacion_original)
            estaciones.append(estacion)
        return estaciones

    def _registrar_linea(self, nombre, escircular: bool) -> Linea:
        nombre_linea = self._nombre_linea(nombre)
        if nombre_linea in self._lineas_por_nombre:
            linea = self._lineas_por_nombre[nombre_linea]
            linea.escircular = bool(linea.escircular or escircular)
            return linea

        linea = Linea(nombre_linea, escircular)
        self._lineas_por_nombre[nombre_linea] = linea
        return linea

    def _registrar_estacion(self, estacion_original) -> Estacion:
        if isinstance(estacion_original, Estacion):
            nombre = estacion_original.nombre
            latitud = estacion_original.latitud
            longitud = estacion_original.longitud
        else:
            nombre = self._nombre_estacion(estacion_original)
            latitud = None
            longitud = None

        if nombre in self._estaciones_por_nombre:
            estacion = self._estaciones_por_nombre[nombre]
            estacion.completar_coordenadas(latitud, longitud)
            return estacion

        estacion = Estacion(nombre, latitud, longitud)
        self._estaciones_por_nombre[nombre] = estacion
        return estacion

    # ------------------------------------------------------------------ #
    #  Ayudas internas
    # ------------------------------------------------------------------ #

    def _obtener_linea(self, nombre_linea) -> Linea:
        nombre = self._nombre_linea(nombre_linea)
        if nombre not in self._lineas_por_nombre:
            raise LineaNoExistenteError(
                f"La linea '{nombre}' no existe en la red."
            )
        return self._lineas_por_nombre[nombre]

    def _validar_linea_existe(self, nombre_linea):
        self._obtener_linea(nombre_linea)

    def _lineas_ordenadas(self) -> list:
        lineas = list(self._grafo_lineas.keys())
        lineas.sort(key=self._clave_linea)
        return lineas

    def _clave_linea(self, linea: Linea):
        return linea.nombre

    def _clave_estacion(self, estacion: Estacion):
        return estacion.nombre

    def _nombre_linea(self, linea) -> str:
        if isinstance(linea, Linea):
            return linea.nombre
        return str(linea).strip()

    def _nombre_estacion(self, estacion) -> str:
        if isinstance(estacion, Estacion):
            return estacion.nombre
        return str(estacion).strip()

    def _debe_ser_circular(self, linea: Linea, estaciones: list) -> bool:
        if linea.escircular:
            return True
        return self._lista_cierra_ciclo(estaciones)

    def _lista_cierra_ciclo(self, estaciones: list) -> bool:
        if len(estaciones) < 2:
            return False
        return estaciones[0] == estaciones[-1]

    def _quitar_cierre_si_repetido(self, estaciones: list, circular: bool) -> list:
        copia = list(estaciones)
        if circular and len(copia) > 1 and copia[0] == copia[-1]:
            copia = copia[:-1]
        return copia

    def _nombres_estaciones_con_cierre(self, linea: Linea) -> list:
        estaciones = []
        for estacion in self._grafo_lineas[linea]:
            estaciones.append(estacion.nombre)

        if linea.escircular and estaciones:
            estaciones.append(estaciones[0])
        return estaciones

    def _estacion_anterior(self, linea: Linea, estaciones: list, indice: int):
        if linea.escircular and len(estaciones) > 1:
            return estaciones[(indice - 1) % len(estaciones)]
        if indice > 0:
            return estaciones[indice - 1]
        return None

    def _estacion_siguiente(self, linea: Linea, estaciones: list, indice: int):
        if linea.escircular and len(estaciones) > 1:
            return estaciones[(indice + 1) % len(estaciones)]
        if indice < len(estaciones) - 1:
            return estaciones[indice + 1]
        return None

    def _nombre_o_none(self, estacion):
        if estacion is None:
            return None
        return estacion.nombre

    def _estructura_comparable(self):
        estructura = []
        for linea in self._lineas_ordenadas():
            estaciones = []
            for estacion in self._grafo_lineas[linea]:
                estaciones.append(
                    (estacion.nombre, estacion.latitud, estacion.longitud)
                )
            estructura.append((linea.nombre, linea.escircular, tuple(estaciones)))
        return tuple(estructura)
