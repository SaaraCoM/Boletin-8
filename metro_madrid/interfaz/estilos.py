# ============================================================================
# estilos.py - Estilos QSS para MetroGraph
# ============================================================================


class Colores:
    """Constantes de color usadas en toda la interfaz."""

    FONDO = "#f8fafc"
    SUPERFICIE = "#ffffff"
    SUPERFICIE_SUAVE = "#f1f5f9"
    PANEL_LATERAL = "#0f1d33"
    PANEL_LATERAL_ACTIVO = "#233e68"
    TEXTO_PRIMARIO = "#111827"
    TEXTO_SECUNDARIO = "#5f6b7d"
    TEXTO_MUTED = "#94a3b8"
    TEXTO_INVERSO = "#f8fafc"
    BORDE = "#d8dee8"
    BORDE_SUAVE = "#e8edf4"
    ROJO = "#e11d35"
    ROJO_HOVER = "#be1230"
    AZUL = "#173763"
    AZUL_CLARO = "#dbeafe"
    VERDE = "#16a34a"
    VERDE_FONDO = "#dff7e9"
    AMBAR = "#f97316"
    AMBAR_FONDO = "#fff7ed"
    MORADO = "#47366e"
    SOMBRA = "rgba(15, 23, 42, 0.08)"

    ACENTO_ROJO = ROJO
    ACENTO_AZUL = AZUL
    EXITO = VERDE
    ADVERTENCIA = AMBAR
    ERROR = ROJO


class Fuentes:
    """Constantes de tipografia."""

    FAMILIA = "'Inter', 'Segoe UI', Arial, sans-serif"
    TAMANO_TITULO = 34
    TAMANO_SECCION = 22
    TAMANO_SUBTITULO = 16
    TAMANO_NORMAL = 14
    TAMANO_PEQUENO = 12
    TAMANO_CARD_VALOR = 30


def obtener_hoja_estilos_global() -> str:
    """Devuelve la hoja de estilos QSS principal."""

    return f"""
    QMainWindow {{
        background-color: {Colores.FONDO};
    }}

    QWidget {{
        color: {Colores.TEXTO_PRIMARIO};
        font-family: {Fuentes.FAMILIA};
        font-size: {Fuentes.TAMANO_NORMAL}px;
    }}

    QScrollArea {{
        border: none;
        background: transparent;
    }}

    QScrollBar:vertical {{
        background: transparent;
        width: 8px;
        margin: 0;
    }}
    QScrollBar::handle:vertical {{
        background: #cbd5e1;
        border-radius: 4px;
        min-height: 32px;
    }}
    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0;
    }}

    QPushButton {{
        background-color: {Colores.ROJO};
        color: {Colores.TEXTO_INVERSO};
        border: none;
        border-radius: 8px;
        padding: 9px 18px;
        font-size: {Fuentes.TAMANO_NORMAL}px;
        font-weight: 600;
    }}
    QPushButton:hover {{
        background-color: {Colores.ROJO_HOVER};
    }}
    QPushButton#boton_rojo {{
        background-color: {Colores.ROJO};
    }}
    QPushButton#boton_rojo:hover {{
        background-color: {Colores.ROJO_HOVER};
    }}
    QPushButton#boton_secundario {{
        background-color: {Colores.AZUL};
        color: {Colores.TEXTO_INVERSO};
    }}
    QPushButton#boton_secundario:hover {{
        background-color: #244d84;
    }}
    QPushButton#boton_claro {{
        background-color: {Colores.SUPERFICIE};
        color: {Colores.TEXTO_PRIMARIO};
        border: 1px solid {Colores.BORDE};
    }}
    QPushButton#boton_claro:hover {{
        background-color: {Colores.SUPERFICIE_SUAVE};
    }}

    QLineEdit, QComboBox {{
        background-color: {Colores.SUPERFICIE};
        border: 1px solid {Colores.BORDE};
        border-radius: 8px;
        padding: 8px 11px;
        color: {Colores.TEXTO_PRIMARIO};
    }}
    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {Colores.AZUL};
    }}
    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}
    QComboBox QAbstractItemView {{
        background-color: {Colores.SUPERFICIE};
        border: 1px solid {Colores.BORDE};
        selection-background-color: {Colores.AZUL_CLARO};
        selection-color: {Colores.TEXTO_PRIMARIO};
        padding: 4px;
    }}

    QTableWidget {{
        background-color: {Colores.SUPERFICIE};
        border: 1px solid {Colores.BORDE};
        border-radius: 10px;
        gridline-color: {Colores.BORDE_SUAVE};
    }}
    QTableWidget::item {{
        padding: 7px 10px;
        border-bottom: 1px solid {Colores.BORDE_SUAVE};
    }}
    QTableWidget::item:selected {{
        background-color: {Colores.AZUL_CLARO};
        color: {Colores.TEXTO_PRIMARIO};
    }}
    QHeaderView::section {{
        background-color: {Colores.SUPERFICIE_SUAVE};
        color: {Colores.TEXTO_SECUNDARIO};
        padding: 9px 10px;
        border: none;
        border-bottom: 1px solid {Colores.BORDE};
        font-weight: 700;
    }}

    QTextEdit {{
        background-color: {Colores.SUPERFICIE_SUAVE};
        border: 1px solid {Colores.BORDE};
        border-radius: 8px;
        padding: 10px;
        color: {Colores.TEXTO_PRIMARIO};
    }}

    QLabel#titulo {{
        font-size: {Fuentes.TAMANO_SECCION}px;
        font-weight: 800;
        color: {Colores.TEXTO_PRIMARIO};
    }}
    QLabel#hero_titulo {{
        font-size: {Fuentes.TAMANO_TITULO}px;
        font-weight: 900;
        color: {Colores.TEXTO_INVERSO};
    }}
    QLabel#hero_subtitulo {{
        font-size: {Fuentes.TAMANO_SUBTITULO}px;
        color: #dbe5f2;
    }}
    QLabel#subtitulo {{
        font-size: {Fuentes.TAMANO_SUBTITULO}px;
        font-weight: 700;
        color: {Colores.TEXTO_PRIMARIO};
    }}
    QLabel#texto_secundario {{
        color: {Colores.TEXTO_SECUNDARIO};
        font-size: {Fuentes.TAMANO_NORMAL}px;
    }}
    QLabel#eyebrow {{
        color: #b9c8dc;
        font-size: {Fuentes.TAMANO_PEQUENO}px;
        letter-spacing: 3px;
    }}
    """
