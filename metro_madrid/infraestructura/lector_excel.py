# ============================================================================
# lector_excel.py — Lectura y validación del Excel de líneas del metro
# ============================================================================
#
# Formato esperado del Excel (por defecto):
#   Fila 1: Cabecera (se ignora).
#   Columna A: Nombre de la línea (str).
#   Columna B: Estaciones separadas por comas (str).
#   Columna C: Número total de paradas esperado (int).
#
# Para líneas circulares (primera == última estación), el conteo esperado
# en columna C debe ser igual al número de entradas menos 1 (la estación
# repetida no se cuenta dos veces).
# ============================================================================

import os
from openpyxl import load_workbook

from dominio.lineas import Lineas
from dominio.excepciones import (
    ExcelVacioError,
    ConteoInconsistenteError,
    FilaInvalidaError,
    FormatoExcelNoSoportadoError,
)


class LectorExcelMetro:
    """
    Lee un archivo Excel con líneas del Metro de Madrid y devuelve
    un objeto Lineas validado.
    """

    def leer(self, ruta: str) -> Lineas:
        """Lee el Excel y devuelve un objeto Lineas con los datos.

        Parámetros:
            ruta: ruta al archivo .xlsx.

        Retorna:
            Lineas — objeto con todas las líneas leídas.

        Lanza:
            FileNotFoundError si el archivo no existe.
            FormatoExcelNoSoportadoError si no es un .xlsx válido.
            ExcelVacioError si no hay datos de líneas.
            ConteoInconsistenteError si alguna línea no coincide con su conteo.
            FilaInvalidaError si alguna fila tiene formato inesperado.
        """
        self._validar_archivo_existe(ruta)

        try:
            libro = load_workbook(ruta, read_only=True, data_only=True)
        except Exception as error:
            raise FormatoExcelNoSoportadoError(
                f"No se pudo abrir el archivo como Excel: {error}"
            )

        hoja = libro.active
        datos_crudos = self._extraer_filas(hoja)
        libro.close()

        if len(datos_crudos) == 0:
            raise ExcelVacioError(
                "El archivo Excel no contiene datos de líneas."
            )

        self.validar_conteos(datos_crudos)

        # Construir el diccionario de líneas
        datos_lineas = {}
        for nombre, estaciones, _ in datos_crudos:
            datos_lineas[nombre] = estaciones

        return Lineas(datos_lineas)

    def validar_conteos(self, datos_crudos: list) -> None:
        """Valida que el conteo declarado coincide con las estaciones leídas.

        Para líneas circulares (primera == última estación), el conteo
        esperado es el número de entradas - 1.
        Para líneas normales, el conteo es el número de entradas.

        Parámetros:
            datos_crudos: lista de tuplas (nombre, lista_estaciones, conteo).

        Lanza:
            ConteoInconsistenteError si hay discrepancias.
        """
        errores = []

        for nombre, estaciones, conteo_esperado in datos_crudos:
            cantidad_entradas = len(estaciones)

            # Determinar si es circular
            es_circular = (
                cantidad_entradas >= 2
                and estaciones[0] == estaciones[-1]
            )

            if es_circular:
                cantidad_real = cantidad_entradas - 1
            else:
                cantidad_real = cantidad_entradas

            if conteo_esperado is not None and cantidad_real != conteo_esperado:
                errores.append(
                    f"  - {nombre}: esperadas {conteo_esperado}, "
                    f"encontradas {cantidad_real}"
                )

        if errores:
            mensaje = "Conteo inconsistente en las siguientes líneas:\n"
            mensaje += "\n".join(errores)
            raise ConteoInconsistenteError(mensaje)

    # ------------------------------------------------------------------ #
    #  Métodos internos
    # ------------------------------------------------------------------ #

    def _extraer_filas(self, hoja) -> list:
        """Extrae las filas válidas de la hoja de cálculo.

        Retorna:
            list[(str, list[str], int | None)] — (nombre, estaciones, conteo)
        """
        datos = []
        primera_fila = True

        for fila in hoja.iter_rows(min_row=1, values_only=True):
            # Saltar cabecera
            if primera_fila:
                primera_fila = False
                # Verificar si parece una cabecera
                if fila[0] is not None and "nea" in str(fila[0]).lower():
                    continue
                # Si no es cabecera, no la saltamos
                primera_fila = False

            # Saltar filas vacías
            if fila[0] is None or str(fila[0]).strip() == "":
                continue

            nombre_linea = str(fila[0]).strip()

            # Validar columna de estaciones
            if len(fila) < 2 or fila[1] is None:
                raise FilaInvalidaError(
                    f"La fila de '{nombre_linea}' no contiene estaciones "
                    f"en la columna B."
                )

            texto_estaciones = str(fila[1]).strip()
            if texto_estaciones == "":
                raise FilaInvalidaError(
                    f"La fila de '{nombre_linea}' tiene la columna de "
                    f"estaciones vacía."
                )

            # Parsear estaciones (separadas por comas)
            partes = texto_estaciones.split(",")
            estaciones = []
            for parte in partes:
                estacion = parte.strip()
                if estacion != "":
                    estaciones.append(estacion)

            if len(estaciones) == 0:
                raise FilaInvalidaError(
                    f"No se pudieron extraer estaciones de '{nombre_linea}'."
                )

            # Conteo esperado (columna C, opcional)
            conteo = None
            if len(fila) >= 3 and fila[2] is not None:
                try:
                    conteo = int(fila[2])
                except (ValueError, TypeError):
                    conteo = None

            datos.append((nombre_linea, estaciones, conteo))

        return datos

    def _validar_archivo_existe(self, ruta: str):
        """Valida que el archivo existe y tiene extensión .xlsx."""
        if not os.path.isfile(ruta):
            raise FileNotFoundError(
                f"No se encontró el archivo: {ruta}"
            )
        _, extension = os.path.splitext(ruta)
        if extension.lower() not in (".xlsx", ".xlsm", ".xltx"):
            raise FormatoExcelNoSoportadoError(
                f"Extensión no soportada: '{extension}'. "
                f"Se espera un archivo .xlsx."
            )
