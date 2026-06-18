# ============================================================================
# red_metro.py - Fachada principal: modelo de grafo de la red de metro
# ============================================================================

from dominio.lineas import Lineas


class RedMetro:


    def __init__(self, lineas: Lineas, estaciones_preservadas: set = None):
        self.lineas = lineas
        if estaciones_preservadas is None:
            self._estaciones_preservadas = self._crear_estaciones_preservadas(lineas)
        else:
            self._estaciones_preservadas = set(estaciones_preservadas)
        self.estaciones = lineas.a_estaciones()
        self._agregar_estaciones_aisladas()

    # ------------------------------------------------------------------ #
    #  Eliminacion no destructiva
    # ------------------------------------------------------------------ #

    def quitar_linea(self, nombre: str):
        """Devuelve una nueva RedMetro sin las conexiones de la linea indicada.

        Las estaciones se conservan como nodos del grafo, aunque tras quitar
        la linea queden sin conexiones.
        """
        nuevas_lineas = self.lineas.sin_linea(nombre)
        return RedMetro(nuevas_lineas, self._estaciones_preservadas)

    def eliminar_linea(self, nombre: str):
        return self.quitar_linea(nombre)

    # ------------------------------------------------------------------ #
    #  Conectividad y componentes
    # ------------------------------------------------------------------ #

    def es_conexo(self) -> bool:
        """Devuelve True si la red tiene una sola componente conexa."""
        return self.numero_componentes() == 1

    def numero_componentes(self) -> int:
        """Devuelve el numero de componentes conexas."""
        return len(self.componentes_conexas())

    def componentes_conexas(self) -> list:
        """Devuelve las componentes conexas como listas de estaciones."""
        adyacencia = self._construir_adyacencia()
        estaciones = list(adyacencia.keys())
        estaciones.sort()

        visitados = set()
        componentes = []

        for estacion in estaciones:
            if estacion not in visitados:
                componente = self._bfs_con_resultado(estacion, adyacencia)
                for nombre_estacion in componente:
                    visitados.add(nombre_estacion)
                componente.sort()
                componentes.append(componente)

        return componentes

    def _contar_componentes(self) -> int:
        """Cuenta el numero de componentes conexas del grafo."""
        return self.numero_componentes()

    def _bfs(self, inicio: str, adyacencia: dict, visitados: set):
        """Marca todas las estaciones alcanzables desde inicio."""
        cola = [inicio]
        visitados.add(inicio)

        while len(cola) > 0:
            actual = cola.pop(0)
            vecinos = list(adyacencia.get(actual, set()))
            vecinos.sort()
            for vecino in vecinos:
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append(vecino)

    def _bfs_con_resultado(self, inicio: str, adyacencia: dict) -> list:
        """Recorrido BFS que devuelve las estaciones visitadas."""
        cola = [inicio]
        visitados = set()
        visitados.add(inicio)
        resultado = []

        while len(cola) > 0:
            actual = cola.pop(0)
            resultado.append(actual)
            vecinos = list(adyacencia.get(actual, set()))
            vecinos.sort()
            for vecino in vecinos:
                if vecino not in visitados:
                    visitados.add(vecino)
                    cola.append(vecino)

        return resultado

    def _construir_adyacencia(self) -> dict:
        """Construye la lista de adyacencia del grafo."""
        adyacencia = {}

        for estacion in self._estaciones_preservadas:
            adyacencia[estacion] = set()

        for nombre_linea in self.lineas.nombres_lineas():
            lista = self.lineas.obtener_estaciones(nombre_linea)
            circular = self.lineas.es_circular(nombre_linea)

            if circular:
                estaciones_unicas = lista[:-1]
            else:
                estaciones_unicas = list(lista)

            for estacion in estaciones_unicas:
                if estacion not in adyacencia:
                    adyacencia[estacion] = set()

            for indice in range(len(estaciones_unicas) - 1):
                actual = estaciones_unicas[indice]
                siguiente = estaciones_unicas[indice + 1]
                adyacencia[actual].add(siguiente)
                adyacencia[siguiente].add(actual)

            if circular and len(estaciones_unicas) >= 2:
                primera = estaciones_unicas[0]
                ultima = estaciones_unicas[-1]
                adyacencia[primera].add(ultima)
                adyacencia[ultima].add(primera)

        return adyacencia

    # ------------------------------------------------------------------ #
    #  Rutas y metricas
    # ------------------------------------------------------------------ #

    def camino_mas_corto(self, origen: str, destino: str) -> list:
        ruta = self.ruta_mas_corta(origen, destino)
        return ruta["estaciones"]

    def trayecto_minimo(self, origen: str, destino: str) -> dict:
        return self.ruta_mas_corta(origen, destino)

    def ruta_mas_corta(self, origen: str, destino: str) -> dict:
        self.estaciones.lineas_de_estacion(origen)
        self.estaciones.lineas_de_estacion(destino)

        if origen == destino:
            return self._crear_ruta(origen, destino, [origen], [])

        adyacencia = self._construir_adyacencia_con_lineas()
        cola = [origen]
        visitados = set()
        visitados.add(origen)
        anteriores = {}

        while len(cola) > 0:
            actual = cola.pop(0)
            vecinos = list(adyacencia.get(actual, {}).keys())
            vecinos.sort()

            for vecino in vecinos:
                if vecino not in visitados:
                    lineas = list(adyacencia[actual][vecino])
                    lineas.sort()
                    visitados.add(vecino)
                    anteriores[vecino] = {
                        "estacion": actual,
                        "linea": lineas[0],
                    }
                    if vecino == destino:
                        return self._reconstruir_ruta(
                            origen, destino, anteriores, adyacencia
                        )
                    cola.append(vecino)

        return self._crear_ruta(origen, destino, [], [])

    def criticidad_linea(self, nombre: str) -> float:
        """Calcula el impacto de eliminar una linea sobre la conectividad."""
        self.lineas.obtener_estaciones(nombre)

        componentes_originales = self.numero_componentes()
        red_sin_linea = self.quitar_linea(nombre)
        componentes_sin_linea = red_sin_linea.numero_componentes()

        return float(componentes_sin_linea - componentes_originales)

    def criticidades_lineas(self) -> list:
        resultado = []
        for nombre in self.lineas.nombres_lineas():
            resultado.append((nombre, self.criticidad_linea(nombre)))

        resultado.sort(key=self._clave_criticidad, reverse=True)
        return resultado

    def lineas_criticas(self) -> list:
        criticidades = self.criticidades_lineas()
        if not criticidades:
            return []

        maximo = criticidades[0][1]
        if maximo <= 0:
            return []

        resultado = []
        for nombre, valor in criticidades:
            if valor == maximo:
                resultado.append(nombre)
        resultado.sort()
        return resultado

    def distancia_km(self, estacion_1: str, estacion_2: str) -> float:
        return self.estaciones.distancia_km(estacion_1, estacion_2)

    def longitud_total_linea(self, nombre_linea: str) -> float:
        return self.lineas.longitud_total_linea(nombre_linea)

    def linea_mas_larga_por_longitud(self) -> str:
        return self.lineas.linea_mas_larga_por_longitud()

    def lineas_con_mas_paradas(self) -> list:
        return self.lineas.lineas_con_mas_paradas()

    def estaciones_compartidas(self) -> list:
        return self.estaciones.estaciones_compartidas()

    def _reconstruir_camino(self, origen: str, destino: str, anteriores: dict) -> list:
        camino = [destino]
        actual = destino

        while actual != origen:
            actual = anteriores[actual]
            camino.insert(0, actual)

        return camino

    def _construir_adyacencia_con_lineas(self) -> dict:
        adyacencia = {}

        for estacion in self._estaciones_preservadas:
            adyacencia[estacion] = {}

        for nombre_linea in self.lineas.nombres_lineas():
            lista = self.lineas.obtener_estaciones(nombre_linea)
            circular = self.lineas.es_circular(nombre_linea)

            if circular:
                estaciones_unicas = lista[:-1]
            else:
                estaciones_unicas = list(lista)

            for estacion in estaciones_unicas:
                if estacion not in adyacencia:
                    adyacencia[estacion] = {}

            for indice in range(len(estaciones_unicas) - 1):
                self._agregar_arista_con_linea(
                    adyacencia,
                    estaciones_unicas[indice],
                    estaciones_unicas[indice + 1],
                    nombre_linea,
                )

            if circular and len(estaciones_unicas) >= 2:
                self._agregar_arista_con_linea(
                    adyacencia,
                    estaciones_unicas[-1],
                    estaciones_unicas[0],
                    nombre_linea,
                )

        return adyacencia

    def _agregar_arista_con_linea(
        self, adyacencia: dict, estacion_a: str, estacion_b: str, linea: str
    ):
        if estacion_b not in adyacencia[estacion_a]:
            adyacencia[estacion_a][estacion_b] = set()
        if estacion_a not in adyacencia[estacion_b]:
            adyacencia[estacion_b][estacion_a] = set()

        adyacencia[estacion_a][estacion_b].add(linea)
        adyacencia[estacion_b][estacion_a].add(linea)

    def _reconstruir_ruta(
        self, origen: str, destino: str, anteriores: dict, adyacencia: dict
    ) -> dict:
        estaciones = [destino]
        lineas_llegada = []
        actual = destino

        while actual != origen:
            dato = anteriores[actual]
            lineas_llegada.insert(0, dato["linea"])
            actual = dato["estacion"]
            estaciones.insert(0, actual)

        self._optimizar_lineas_ruta(estaciones, lineas_llegada, adyacencia)
        pasos = self._agrupar_pasos_ruta(estaciones, lineas_llegada)
        return self._crear_ruta(origen, destino, estaciones, pasos)

    def _optimizar_lineas_ruta(
        self, estaciones: list, lineas_llegada: list, adyacencia: dict
    ):
        """Mantiene la linea actual si el siguiente tramo tambien la permite."""
        if len(estaciones) < 3:
            return

        for indice in range(len(lineas_llegada) - 1):
            linea_actual = lineas_llegada[indice]
            linea_siguiente = lineas_llegada[indice + 1]
            if linea_actual == linea_siguiente:
                continue

            estacion_actual = estaciones[indice + 1]
            estacion_siguiente = estaciones[indice + 2]
            lineas_tramo = adyacencia.get(estacion_actual, {}).get(
                estacion_siguiente, set()
            )
            if linea_actual in lineas_tramo:
                lineas_llegada[indice + 1] = linea_actual

    def _agrupar_pasos_ruta(self, estaciones: list, lineas_llegada: list) -> list:
        pasos = []
        if len(estaciones) < 2:
            return pasos

        indice = 0
        while indice < len(lineas_llegada):
            linea = lineas_llegada[indice]
            estaciones_tramo = [estaciones[indice]]

            while indice < len(lineas_llegada) and lineas_llegada[indice] == linea:
                estaciones_tramo.append(estaciones[indice + 1])
                indice += 1

            pasos.append({
                "linea": linea,
                "origen": estaciones_tramo[0],
                "destino": estaciones_tramo[-1],
                "estaciones": estaciones_tramo,
                "paradas": len(estaciones_tramo) - 1,
            })

        return pasos

    def _crear_ruta(
        self, origen: str, destino: str, estaciones: list, pasos: list
    ) -> dict:
        total_paradas = 0
        if estaciones:
            total_paradas = len(estaciones) - 1

        transbordos = 0
        if len(pasos) > 1:
            transbordos = len(pasos) - 1

        tiempo_estimado = total_paradas * 2 + transbordos * 4

        return {
            "origen": origen,
            "destino": destino,
            "estaciones": estaciones,
            "pasos": pasos,
            "paradas": total_paradas,
            "transbordos": transbordos,
            "tiempo_estimado": tiempo_estimado,
        }

    def _clave_criticidad(self, elemento: tuple):
        """Clave explicita para ordenar criticidades."""
        nombre, valor = elemento
        return (valor, nombre)

    def _crear_estaciones_preservadas(self, lineas: Lineas) -> set:
        estaciones = set()
        for nombre_linea in lineas.nombres_lineas():
            lista = lineas.obtener_estaciones(nombre_linea)
            circular = lineas.es_circular(nombre_linea)
            if circular:
                visibles = lista[:-1]
            else:
                visibles = list(lista)
            for estacion in visibles:
                estaciones.add(estacion)
        return estaciones

    def _agregar_estaciones_aisladas(self):
        for estacion in self._estaciones_preservadas:
            if estacion not in self.estaciones.lineas_por_estacion:
                self.estaciones.agregar_estacion_aislada(estacion)

    # ------------------------------------------------------------------ #
    #  Delegaciones a Estaciones / Lineas
    # ------------------------------------------------------------------ #

    def comparten_linea(self, estacion_1: str, estacion_2: str) -> bool:
        return self.estaciones.comparten_linea(estacion_1, estacion_2)

    def estan_en_misma_linea(self, estacion_1: str, estacion_2: str) -> bool:
        return self.estaciones.estan_en_misma_linea(estacion_1, estacion_2)

    def conectadas_con_un_transbordo(
        self, estacion_1: str, estacion_2: str
    ) -> bool:
        return self.estaciones.conectadas_con_un_transbordo(estacion_1, estacion_2)

    def lineas_comunes(self, estacion_1: str, estacion_2: str) -> list:
        return self.estaciones.lineas_comunes(estacion_1, estacion_2)

    def estaciones_con_mas_lineas(self) -> list:
        return self.estaciones.estaciones_con_mas_lineas()

    def es_circular(self, nombre_linea: str) -> bool:
        return self.lineas.es_circular(nombre_linea)

    def lineas_de_estacion(self, nombre_estacion: str) -> set:
        return self.estaciones.lineas_de_estacion(nombre_estacion)

    # ------------------------------------------------------------------ #
    #  Representacion
    # ------------------------------------------------------------------ #

    def __repr__(self) -> str:
        n_lineas = self.lineas.numero_lineas()
        n_estaciones = self.estaciones.numero_estaciones()
        return f"RedMetro({n_lineas} lineas, {n_estaciones} estaciones)"
