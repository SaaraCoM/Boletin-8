# ============================================================================
# linea.py - Entidad Linea del modelo de metro
# ============================================================================


class Linea:
    """Representa una linea de metro.

    Dos lineas se consideran iguales si tienen el mismo nombre. Esto permite
    usarlas como claves de diccionario sin depender de si son circulares.
    """

    def __init__(self, nombre: str, escircular: bool = False):
        self._nombre = str(nombre).strip()
        self.escircular = bool(escircular)

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def es_circular(self) -> bool:
        return self.escircular

    def equals(self, otra) -> bool:
        return self == otra

    def __eq__(self, otra) -> bool:
        if not isinstance(otra, Linea):
            return False
        return self.nombre == otra.nombre

    def __hash__(self) -> int:
        return hash(self.nombre)

    def __repr__(self) -> str:
        return f"Linea({self.nombre!r}, escircular={self.escircular})"
