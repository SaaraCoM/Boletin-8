# ============================================================================
# geocodificacion.py - Servicio para rutas por direccion
# ============================================================================

import json
import math
import urllib.parse
import urllib.request

from aplicacion.catalogo_lovely import CatalogoLovelyMetro


class ServicioGeocodificacionMadrid:
    """Resuelve direcciones de Madrid y busca la estacion conocida mas cercana."""

    URL_NOMINATIM = "https://nominatim.openstreetmap.org/search"

    def geocodificar(self, direccion: str) -> dict:
        texto = direccion.strip()
        if not texto:
            return {}

        parametros = {
            "format": "json",
            "limit": "1",
            "q": texto + ", Madrid, España",
        }
        url = self.URL_NOMINATIM + "?" + urllib.parse.urlencode(parametros)
        peticion = urllib.request.Request(
            url,
            headers={
                "Accept-Language": "es",
                "User-Agent": "MetroGraphMadrid/1.0",
            },
        )

        with urllib.request.urlopen(peticion, timeout=8) as respuesta:
            contenido = respuesta.read().decode("utf-8")
            datos = json.loads(contenido)

        if not datos:
            return {}

        primero = datos[0]
        return {
            "lat": float(primero["lat"]),
            "lon": float(primero["lon"]),
            "etiqueta": primero.get("display_name", texto),
        }

    def estacion_mas_cercana(self, latitud: float, longitud: float, estaciones: list) -> dict:
        mejor_nombre = ""
        mejor_distancia = 0.0
        primera = True

        for estacion in estaciones:
            coordenada = CatalogoLovelyMetro.coordenada_estacion(estacion)
            if coordenada is None:
                continue

            distancia = self._distancia_km(
                latitud,
                longitud,
                coordenada[0],
                coordenada[1],
            )
            if primera or distancia < mejor_distancia:
                mejor_nombre = estacion
                mejor_distancia = distancia
                primera = False

        if not mejor_nombre:
            return {}

        return {
            "nombre": mejor_nombre,
            "km": mejor_distancia,
        }

    def _distancia_km(
        self, lat_a: float, lon_a: float, lat_b: float, lon_b: float
    ) -> float:
        radio_tierra = 6371.0
        delta_lat = math.radians(lat_b - lat_a)
        delta_lon = math.radians(lon_b - lon_a)
        rad_lat_a = math.radians(lat_a)
        rad_lat_b = math.radians(lat_b)

        valor = math.sin(delta_lat / 2) ** 2
        valor += (
            math.cos(rad_lat_a)
            * math.cos(rad_lat_b)
            * math.sin(delta_lon / 2) ** 2
        )

        return radio_tierra * 2 * math.atan2(math.sqrt(valor), math.sqrt(1 - valor))
