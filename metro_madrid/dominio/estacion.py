# ============================================================================
# estacion.py - Entidad Estacion del modelo de metro
# ============================================================================

import math

from dominio.excepciones import InformacionInsuficienteError


class Estacion:
    """Representa una estacion de metro con coordenadas opcionales.

    Dos estaciones se consideran iguales si tienen el mismo nombre. La latitud
    y la longitud se usan para calculos geograficos cuando estan disponibles.
    """

    def __init__(self, nombre: str, latitud=None, longitud=None):
        self._nombre = str(nombre).strip()
        self.latitud = self._convertir_coordenada(latitud)
        self.longitud = self._convertir_coordenada(longitud)

    @property
    def nombre(self) -> str:
        return self._nombre

    def completar_coordenadas(self, latitud, longitud):
        """Rellena coordenadas solo si la estacion aun no las tenia."""
        if self.latitud is None and latitud is not None:
            self.latitud = self._convertir_coordenada(latitud)
        if self.longitud is None and longitud is not None:
            self.longitud = self._convertir_coordenada(longitud)

    def distancia_km(self, otra) -> float:
        if not isinstance(otra, Estacion):
            otra = Estacion(str(otra))

        self._validar_coordenadas()
        otra._validar_coordenadas()

        radio_tierra = 6371.0
        delta_latitud = math.radians(otra.latitud - self.latitud)
        delta_longitud = math.radians(otra.longitud - self.longitud)
        latitud_a = math.radians(self.latitud)
        latitud_b = math.radians(otra.latitud)

        valor = math.sin(delta_latitud / 2) ** 2
        valor += (
            math.cos(latitud_a)
            * math.cos(latitud_b)
            * math.sin(delta_longitud / 2) ** 2
        )

        return radio_tierra * 2 * math.atan2(math.sqrt(valor), math.sqrt(1 - valor))

    def equals(self, otra) -> bool:
        return self == otra

    def __eq__(self, otra) -> bool:
        if not isinstance(otra, Estacion):
            return False
        return self.nombre == otra.nombre

    def __hash__(self) -> int:
        return hash(self.nombre)

    def __repr__(self) -> str:
        return (
            f"Estacion({self.nombre!r}, "
            f"latitud={self.latitud!r}, longitud={self.longitud!r})"
        )

    def _validar_coordenadas(self):
        if self.latitud is None or self.longitud is None:
            raise InformacionInsuficienteError(
                "No hay latitud/longitud suficientes para calcular distancia "
                f"de la estacion '{self.nombre}'."
            )

    def _convertir_coordenada(self, valor):
        if valor is None or valor == "":
            return None
        return float(valor)
