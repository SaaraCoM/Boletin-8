# ============================================================================
# estaciones.py - Vista de la red organizada por estaciones
# ============================================================================

from dominio.estacion import Estacion
from dominio.linea import Linea
from dominio.excepciones import (
    EstacionNoExistenteError,
    InformacionInsuficienteError,
)


class Estaciones:
    """Representa la red como estacion -> linea -> orden.

    El estado principal exigido por el Boletin 9 es grafo_estaciones:
    dict[Estacion, dict[Linea, int]].

    El formato antiguo dict[str, set[str]] se mantiene como entrada valida,
    pero no contiene orden real para reconstruir lineas sin datos auxiliares.
    """

    def __init__(self, grafo_estaciones: dict, vecinos_por_linea: dict = None):
        self._grafo_estaciones = {}
        self._estaciones_por_nombre = {}
        self._lineas_por_nombre = {}
        self._vecinos_por_linea = {}
        self._tiene_orden_real = False

        if vecinos_por_linea is not None:
            self._vecinos_por_linea = vecinos_por_linea

        self._cargar_grafo(grafo_estaciones)
        self._refrescar_vista_compatibilidad()

    # ------------------------------------------------------------------ #
    #  Propiedades
    # ------------------------------------------------------------------ #

    @property
    def grafo_estaciones(self) -> dict:
        copia = {}
        for estacion, lineas in self._grafo_estaciones.items():
            copia[estacion] = dict(lineas)
        return copia

    # ------------------------------------------------------------------ #
    #  Conversion a Lineas
    # ------------------------------------------------------------------ #

    def to_lineas(self):
        from dominio.lineas import Lineas

        if self._tiene_orden_real:
            return self._lineas_desde_grafo()

        if self._vecinos_por_linea:
            return self._lineas_desde_vecinos()

        raise InformacionInsuficienteError(
            "No hay informacion de orden para reconstruir las lineas. "
            "Este objeto Estaciones fue creado sin posiciones ni vecinos."
        )

    def a_lineas(self):
        return self.to_lineas()

    # ------------------------------------------------------------------ #
    #  Consultas
    # ------------------------------------------------------------------ #

    def comparten_linea(self, estacion_1, estacion_2) -> bool:
        estacion_a = self._obtener_estacion(estacion_1)
        estacion_b = self._obtener_estacion(estacion_2)

        lineas_a = self._grafo_estaciones[estacion_a]
        lineas_b = self._grafo_estaciones[estacion_b]

        for linea in lineas_a:
            if linea in lineas_b:
                return True
        return False

    def estan_en_misma_linea(self, estacion_1, estacion_2) -> bool:
        return self.comparten_linea(estacion_1, estacion_2)

    def lineas_comunes(self, estacion_1, estacion_2) -> list:
        estacion_a = self._obtener_estacion(estacion_1)
        estacion_b = self._obtener_estacion(estacion_2)

        lineas_a = self._grafo_estaciones[estacion_a]
        lineas_b = self._grafo_estaciones[estacion_b]

        comunes = []
        for linea in lineas_a:
            if linea in lineas_b:
                comunes.append(linea.nombre)
        comunes.sort()
        return comunes

    def conectadas_con_un_transbordo(self, estacion_1, estacion_2) -> bool:
        estacion_a = self._obtener_estacion(estacion_1)
        estacion_b = self._obtener_estacion(estacion_2)

        if self.comparten_linea(estacion_a, estacion_b):
            return False

        lineas_a = self._grafo_estaciones[estacion_a]
        lineas_b = self._grafo_estaciones[estacion_b]

        for linea_origen in lineas_a:
            for linea_destino in lineas_b:
                if linea_origen == linea_destino:
                    continue
                if self._existe_estacion_de_transbordo(linea_origen, linea_destino):
                    return True
        return False

    def estaciones_con_mas_lineas(self) -> list:
        if not self._grafo_estaciones:
            return []

        maximo = self.max_lineas_por_estacion()
        resultado = []

        for estacion in self._grafo_estaciones:
            if len(self._grafo_estaciones[estacion]) == maximo:
                resultado.append(estacion.nombre)

        resultado.sort()
        return resultado

    def estaciones_compartidas(self) -> list:
        resultado = []

        for estacion in self._grafo_estaciones:
            lineas = self._nombres_lineas_de_estacion(estacion)
            if len(lineas) > 1:
                resultado.append((estacion.nombre, len(lineas), lineas))

        resultado.sort(key=self._clave_estacion_compartida, reverse=True)
        return resultado

    def lineas_de_estacion(self, nombre_estacion) -> set:
        estacion = self._obtener_estacion(nombre_estacion)
        lineas = set()
        for linea in self._grafo_estaciones[estacion]:
            lineas.add(linea.nombre)
        return lineas

    def nombres_estaciones(self) -> list:
        nombres = []
        for estacion in self._grafo_estaciones:
            nombres.append(estacion.nombre)
        nombres.sort()
        return nombres

    def numero_estaciones(self) -> int:
        return len(self._grafo_estaciones)

    def max_lineas_por_estacion(self) -> int:
        if not self._grafo_estaciones:
            return 0

        maximo = 0
        for estacion in self._grafo_estaciones:
            cantidad = len(self._grafo_estaciones[estacion])
            if cantidad > maximo:
                maximo = cantidad
        return maximo

    def distancia_km(self, estacion_1, estacion_2) -> float:
        estacion_a = self._obtener_estacion(estacion_1)
        estacion_b = self._obtener_estacion(estacion_2)
        return estacion_a.distancia_km(estacion_b)

    def agregar_estacion_aislada(self, estacion):
        estacion_objeto = self._registrar_estacion(estacion)
        if estacion_objeto not in self._grafo_estaciones:
            self._grafo_estaciones[estacion_objeto] = {}
        self._refrescar_vista_compatibilidad()

    # ------------------------------------------------------------------ #
    #  Igualdad logica
    # ------------------------------------------------------------------ #

    def equals(self, otro) -> bool:
        return self == otro

    def __eq__(self, otro) -> bool:
        if not isinstance(otro, Estaciones):
            return False
        return self._estructura_comparable() == otro._estructura_comparable()

    def __repr__(self) -> str:
        return f"Estaciones({len(self._grafo_estaciones)} estaciones)"

    # ------------------------------------------------------------------ #
    #  Carga interna
    # ------------------------------------------------------------------ #

    def _cargar_grafo(self, grafo_estaciones: dict):
        for estacion_original, lineas_originales in grafo_estaciones.items():
            estacion = self._registrar_estacion(estacion_original)
            self._grafo_estaciones[estacion] = {}

            if self._valor_tiene_orden(lineas_originales):
                self._tiene_orden_real = True
                self._cargar_lineas_con_orden(estacion, lineas_originales)
            else:
                self._cargar_lineas_sin_orden(estacion, lineas_originales)

    def _valor_tiene_orden(self, lineas_originales) -> bool:
        return isinstance(lineas_originales, dict)

    def _cargar_lineas_con_orden(self, estacion: Estacion, lineas_originales: dict):
        for linea_original, orden in lineas_originales.items():
            linea = self._registrar_linea(linea_original)
            self._grafo_estaciones[estacion][linea] = int(orden)

    def _cargar_lineas_sin_orden(self, estacion: Estacion, lineas_originales):
        for linea_original in lineas_originales:
            linea = self._registrar_linea(linea_original)
            self._grafo_estaciones[estacion][linea] = 0

    def _registrar_estacion(self, estacion_original) -> Estacion:
        if isinstance(estacion_original, Estacion):
            nombre = estacion_original.nombre
            latitud = estacion_original.latitud
            longitud = estacion_original.longitud
        else:
            nombre = str(estacion_original).strip()
            latitud = None
            longitud = None

        if nombre in self._estaciones_por_nombre:
            estacion = self._estaciones_por_nombre[nombre]
            estacion.completar_coordenadas(latitud, longitud)
            return estacion

        estacion = Estacion(nombre, latitud, longitud)
        self._estaciones_por_nombre[nombre] = estacion
        return estacion

    def _registrar_linea(self, linea_original) -> Linea:
        if isinstance(linea_original, Linea):
            nombre = linea_original.nombre
            circular = linea_original.escircular
        else:
            nombre = str(linea_original).strip()
            circular = False

        if nombre in self._lineas_por_nombre:
            linea = self._lineas_por_nombre[nombre]
            linea.escircular = bool(linea.escircular or circular)
            return linea

        linea = Linea(nombre, circular)
        self._lineas_por_nombre[nombre] = linea
        return linea

    # ------------------------------------------------------------------ #
    #  Reconstruccion interna
    # ------------------------------------------------------------------ #

    def _lineas_desde_grafo(self):
        from dominio.lineas import Lineas

        estaciones_por_linea = {}
        lineas_por_nombre = {}

        for estacion, lineas in self._grafo_estaciones.items():
            for linea, orden in lineas.items():
                if linea.nombre not in estaciones_por_linea:
                    estaciones_por_linea[linea.nombre] = []
                    lineas_por_nombre[linea.nombre] = linea
                estaciones_por_linea[linea.nombre].append((orden, estacion))

        grafo_lineas = {}
        nombres_lineas = list(estaciones_por_linea.keys())
        nombres_lineas.sort()

        for nombre_linea in nombres_lineas:
            pares = estaciones_por_linea[nombre_linea]
            pares.sort(key=self._clave_orden_estacion)
            linea = lineas_por_nombre[nombre_linea]
            estaciones = []
            for par in pares:
                estaciones.append(par[1])
            grafo_lineas[linea] = estaciones

        return Lineas(grafo_lineas)

    def _lineas_desde_vecinos(self):
        from dominio.lineas import Lineas

        datos = {}

        for nombre_linea, vecinos in self._vecinos_por_linea.items():
            inicio = None
            es_circular = True

            for estacion in vecinos:
                anterior, siguiente = vecinos[estacion]
                if anterior is None:
                    inicio = estacion
                    es_circular = False
                    break

            if es_circular:
                claves = list(vecinos.keys())
                inicio = claves[0]

            orden = [inicio]
            actual = inicio

            while True:
                anterior, siguiente = vecinos[actual]
                if siguiente is None:
                    break
                if siguiente == inicio:
                    orden.append(inicio)
                    break
                orden.append(siguiente)
                actual = siguiente

            datos[nombre_linea] = orden

        return Lineas(datos)

    # ------------------------------------------------------------------ #
    #  Validacion y ayudas internas
    # ------------------------------------------------------------------ #

    def _obtener_estacion(self, nombre_estacion) -> Estacion:
        if isinstance(nombre_estacion, Estacion):
            nombre = nombre_estacion.nombre
        else:
            nombre = str(nombre_estacion).strip()

        if nombre not in self._estaciones_por_nombre:
            raise EstacionNoExistenteError(
                f"La estacion '{nombre}' no existe en la red."
            )
        return self._estaciones_por_nombre[nombre]

    def _validar_estacion_existe(self, nombre_estacion):
        self._obtener_estacion(nombre_estacion)

    def _existe_estacion_de_transbordo(self, linea_a: Linea, linea_b: Linea) -> bool:
        for estacion in self._grafo_estaciones:
            lineas = self._grafo_estaciones[estacion]
            if linea_a in lineas and linea_b in lineas:
                return True
        return False

    def _nombres_lineas_de_estacion(self, estacion: Estacion) -> list:
        lineas = []
        for linea in self._grafo_estaciones[estacion]:
            lineas.append(linea.nombre)
        lineas.sort()
        return lineas

    def _clave_estacion_compartida(self, elemento: tuple):
        nombre, cantidad, lineas = elemento
        return (cantidad, nombre)

    def _clave_orden_estacion(self, elemento: tuple):
        orden, estacion = elemento
        return (orden, estacion.nombre)

    def _refrescar_vista_compatibilidad(self):
        self.lineas_por_estacion = {}
        for estacion, lineas in self._grafo_estaciones.items():
            nombres = set()
            for linea in lineas:
                nombres.add(linea.nombre)
            self.lineas_por_estacion[estacion.nombre] = nombres

    def _estructura_comparable(self):
        estructura = []
        estaciones = list(self._grafo_estaciones.keys())
        estaciones.sort(key=self._clave_estacion)

        for estacion in estaciones:
            lineas = []
            for linea, orden in self._grafo_estaciones[estacion].items():
                lineas.append((linea.nombre, linea.escircular, orden))
            lineas.sort()
            estructura.append(
                (
                    estacion.nombre,
                    estacion.latitud,
                    estacion.longitud,
                    tuple(lineas),
                )
            )
        return tuple(estructura)

    def _clave_estacion(self, estacion: Estacion):
        return estacion.nombre
