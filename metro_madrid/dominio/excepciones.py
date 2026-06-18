# ============================================================================
# excepciones.py — Excepciones propias del dominio Metro de Madrid
# ============================================================================


class InformacionInsuficienteError(Exception):
    """Se lanza cuando no hay datos suficientes para reconstruir líneas
    desde la vista por estaciones (por ejemplo, si faltan vecinos)."""
    pass


class LineaNoExistenteError(Exception):
    """Se lanza cuando se intenta acceder a una línea que no existe."""
    pass


class EstacionNoExistenteError(Exception):
    """Se lanza cuando se intenta acceder a una estación que no existe."""
    pass


class ExcelVacioError(Exception):
    """Se lanza cuando el Excel no contiene datos válidos."""
    pass


class ConteoInconsistenteError(Exception):
    """Se lanza cuando el número de estaciones leídas no coincide
    con el valor declarado en la columna de conteo del Excel."""
    pass


class FilaInvalidaError(Exception):
    """Se lanza cuando una fila del Excel tiene un formato inesperado."""
    pass


class FormatoExcelNoSoportadoError(Exception):
    """Se lanza cuando el archivo no tiene el formato esperado
    (por ejemplo, no es un .xlsx válido)."""
    pass
