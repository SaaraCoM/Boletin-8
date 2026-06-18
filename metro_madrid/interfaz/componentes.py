# ============================================================================
# componentes.py - Widgets reutilizables para MetroGraph
# ============================================================================

import math

from PySide6.QtWidgets import (
    QFrame, QLabel, QVBoxLayout, QHBoxLayout, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QTextEdit,
    QSizePolicy, QGraphicsView, QGraphicsScene,
)
from PySide6.QtCore import Qt, Signal, QUrl, QSize, QPointF
from PySide6.QtGui import (
    QBrush, QColor, QPen, QFont, QDesktopServices,
    QPainter, QPainterPath, QIcon, QPixmap, QPolygonF,
)

from aplicacion.catalogo_lovely import CatalogoLovelyMetro
from interfaz.estilos import Colores, Fuentes


class IconosLovely:
    """Factoria de iconos lineales inspirados en lucide para PySide."""

    @classmethod
    def crear(cls, nombre: str, color: str, tamano: int = 18) -> QIcon:
        pixmap = QPixmap(tamano, tamano)
        pixmap.fill(Qt.transparent)

        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        escala = tamano / 18
        pen = QPen(QColor(color), max(1.4, 1.8 * escala))
        pen.setCapStyle(Qt.RoundCap)
        pen.setJoinStyle(Qt.RoundJoin)
        painter.setPen(pen)
        painter.setBrush(Qt.NoBrush)

        if nombre == "home":
            cls._dibujar_home(painter, escala)
        elif nombre == "upload":
            cls._dibujar_upload(painter, escala)
        elif nombre == "map":
            cls._dibujar_map(painter, escala)
        elif nombre == "branch":
            cls._dibujar_branch(painter, escala)
        elif nombre == "pin":
            cls._dibujar_pin(painter, escala)
        elif nombre == "search":
            cls._dibujar_search(painter, escala)
        elif nombre == "network":
            cls._dibujar_network(painter, escala)
        elif nombre == "file":
            cls._dibujar_file(painter, escala)
        elif nombre == "check":
            cls._dibujar_check(painter, escala)
        elif nombre == "warning":
            cls._dibujar_warning(painter, escala)
        elif nombre == "database":
            cls._dibujar_database(painter, escala)
        elif nombre == "shield":
            cls._dibujar_shield(painter, escala)
        elif nombre == "arrow":
            cls._dibujar_arrow(painter, escala)
        elif nombre == "moon":
            cls._dibujar_moon(painter, escala)
        elif nombre == "sun":
            cls._dibujar_sun(painter, escala)
        elif nombre == "star":
            cls._dibujar_star(painter, escala)
        elif nombre == "repeat":
            cls._dibujar_repeat(painter, escala)
        elif nombre == "navigation":
            cls._dibujar_navigation(painter, escala)
        elif nombre == "zoom_in":
            cls._dibujar_zoom(painter, escala, True)
        elif nombre == "zoom_out":
            cls._dibujar_zoom(painter, escala, False)
        elif nombre == "maximize":
            cls._dibujar_maximize(painter, escala)
        else:
            cls._dibujar_file(painter, escala)

        painter.end()
        return QIcon(pixmap)

    @classmethod
    def pixmap(cls, nombre: str, color: str, tamano: int = 18) -> QPixmap:
        return cls.crear(nombre, color, tamano).pixmap(tamano, tamano)

    @staticmethod
    def _punto(x: float, y: float, escala: float) -> QPointF:
        return QPointF(x * escala, y * escala)

    @classmethod
    def _dibujar_home(cls, painter: QPainter, escala: float):
        painter.drawPolyline(QPolygonF([
            cls._punto(3, 8, escala), cls._punto(9, 3, escala),
            cls._punto(15, 8, escala),
        ]))
        painter.drawRect(5 * escala, 8 * escala, 8 * escala, 7 * escala)

    @classmethod
    def _dibujar_upload(cls, painter: QPainter, escala: float):
        painter.drawLine(cls._punto(9, 3, escala), cls._punto(9, 12, escala))
        painter.drawPolyline(QPolygonF([
            cls._punto(5.5, 6.5, escala), cls._punto(9, 3, escala),
            cls._punto(12.5, 6.5, escala),
        ]))
        painter.drawLine(cls._punto(4, 14, escala), cls._punto(14, 14, escala))

    @classmethod
    def _dibujar_map(cls, painter: QPainter, escala: float):
        painter.drawPolyline(QPolygonF([
            cls._punto(3, 5, escala), cls._punto(6.8, 3.5, escala),
            cls._punto(11.2, 5, escala), cls._punto(15, 3.8, escala),
            cls._punto(15, 13, escala), cls._punto(11.2, 14.3, escala),
            cls._punto(6.8, 13, escala), cls._punto(3, 14.2, escala),
            cls._punto(3, 5, escala),
        ]))
        painter.drawLine(cls._punto(6.8, 3.5, escala), cls._punto(6.8, 13, escala))
        painter.drawLine(cls._punto(11.2, 5, escala), cls._punto(11.2, 14.3, escala))

    @classmethod
    def _dibujar_branch(cls, painter: QPainter, escala: float):
        painter.drawEllipse(3 * escala, 3 * escala, 4 * escala, 4 * escala)
        painter.drawEllipse(11 * escala, 10 * escala, 4 * escala, 4 * escala)
        painter.drawEllipse(3 * escala, 11 * escala, 4 * escala, 4 * escala)
        painter.drawLine(cls._punto(7, 5, escala), cls._punto(10.8, 11.5, escala))
        painter.drawLine(cls._punto(5, 7, escala), cls._punto(5, 11, escala))

    @classmethod
    def _dibujar_pin(cls, painter: QPainter, escala: float):
        path = QPainterPath()
        path.moveTo(9 * escala, 15 * escala)
        path.cubicTo(5 * escala, 10 * escala, 4 * escala, 7 * escala, 6 * escala, 4.5 * escala)
        path.cubicTo(7.6 * escala, 2.5 * escala, 10.4 * escala, 2.5 * escala, 12 * escala, 4.5 * escala)
        path.cubicTo(14 * escala, 7 * escala, 13 * escala, 10 * escala, 9 * escala, 15 * escala)
        painter.drawPath(path)
        painter.drawEllipse(7.3 * escala, 5.7 * escala, 3.4 * escala, 3.4 * escala)

    @classmethod
    def _dibujar_search(cls, painter: QPainter, escala: float):
        painter.drawEllipse(4 * escala, 4 * escala, 7 * escala, 7 * escala)
        painter.drawLine(cls._punto(10, 10, escala), cls._punto(14, 14, escala))

    @classmethod
    def _dibujar_network(cls, painter: QPainter, escala: float):
        painter.drawRect(7 * escala, 2.8 * escala, 4 * escala, 4 * escala)
        painter.drawRect(3 * escala, 11 * escala, 4 * escala, 4 * escala)
        painter.drawRect(11 * escala, 11 * escala, 4 * escala, 4 * escala)
        painter.drawLine(cls._punto(9, 6.8, escala), cls._punto(9, 9, escala))
        painter.drawLine(cls._punto(9, 9, escala), cls._punto(5, 11, escala))
        painter.drawLine(cls._punto(9, 9, escala), cls._punto(13, 11, escala))

    @classmethod
    def _dibujar_file(cls, painter: QPainter, escala: float):
        painter.drawRect(5 * escala, 3 * escala, 8 * escala, 12 * escala)
        painter.drawLine(cls._punto(9.5, 3, escala), cls._punto(13, 6.5, escala))
        painter.drawLine(cls._punto(8, 8, escala), cls._punto(11, 8, escala))
        painter.drawLine(cls._punto(8, 11, escala), cls._punto(11, 11, escala))

    @classmethod
    def _dibujar_check(cls, painter: QPainter, escala: float):
        painter.drawEllipse(3 * escala, 3 * escala, 12 * escala, 12 * escala)
        painter.drawPolyline(QPolygonF([
            cls._punto(6.2, 9, escala), cls._punto(8.2, 11, escala),
            cls._punto(12, 7, escala),
        ]))

    @classmethod
    def _dibujar_warning(cls, painter: QPainter, escala: float):
        painter.drawPolygon(QPolygonF([
            cls._punto(9, 3, escala), cls._punto(15, 14, escala),
            cls._punto(3, 14, escala),
        ]))
        painter.drawLine(cls._punto(9, 7, escala), cls._punto(9, 10, escala))
        painter.drawPoint(cls._punto(9, 12, escala))

    @classmethod
    def _dibujar_database(cls, painter: QPainter, escala: float):
        painter.drawEllipse(4 * escala, 3 * escala, 10 * escala, 4 * escala)
        painter.drawLine(cls._punto(4, 5, escala), cls._punto(4, 13, escala))
        painter.drawLine(cls._punto(14, 5, escala), cls._punto(14, 13, escala))
        painter.drawEllipse(4 * escala, 11 * escala, 10 * escala, 4 * escala)
        painter.drawArc(4 * escala, 7 * escala, 10 * escala, 4 * escala, 180 * 16, 180 * 16)

    @classmethod
    def _dibujar_shield(cls, painter: QPainter, escala: float):
        painter.drawPolygon(QPolygonF([
            cls._punto(9, 3, escala), cls._punto(14, 5, escala),
            cls._punto(13, 11, escala), cls._punto(9, 15, escala),
            cls._punto(5, 11, escala), cls._punto(4, 5, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(6.7, 8.8, escala), cls._punto(8.5, 10.5, escala),
            cls._punto(11.5, 7.2, escala),
        ]))

    @classmethod
    def _dibujar_arrow(cls, painter: QPainter, escala: float):
        painter.drawLine(cls._punto(4, 9, escala), cls._punto(14, 9, escala))
        painter.drawPolyline(QPolygonF([
            cls._punto(10.5, 5.5, escala), cls._punto(14, 9, escala),
            cls._punto(10.5, 12.5, escala),
        ]))

    @classmethod
    def _dibujar_moon(cls, painter: QPainter, escala: float):
        path = QPainterPath()
        path.moveTo(12 * escala, 3.2 * escala)
        path.cubicTo(8 * escala, 4 * escala, 5.5 * escala, 7.2 * escala, 6.5 * escala, 10.8 * escala)
        path.cubicTo(7.5 * escala, 14 * escala, 11 * escala, 15 * escala, 14 * escala, 13.2 * escala)
        path.cubicTo(10.4 * escala, 13 * escala, 8 * escala, 10.3 * escala, 8.6 * escala, 7 * escala)
        path.cubicTo(9 * escala, 5.2 * escala, 10.3 * escala, 3.9 * escala, 12 * escala, 3.2 * escala)
        painter.drawPath(path)

    @classmethod
    def _dibujar_sun(cls, painter: QPainter, escala: float):
        painter.drawEllipse(6.3 * escala, 6.3 * escala, 5.4 * escala, 5.4 * escala)
        for x1, y1, x2, y2 in [
            (9, 2, 9, 4), (9, 14, 9, 16), (2, 9, 4, 9), (14, 9, 16, 9),
            (4, 4, 5.4, 5.4), (12.6, 12.6, 14, 14),
            (14, 4, 12.6, 5.4), (5.4, 12.6, 4, 14),
        ]:
            painter.drawLine(cls._punto(x1, y1, escala), cls._punto(x2, y2, escala))

    @classmethod
    def _dibujar_star(cls, painter: QPainter, escala: float):
        painter.drawPolygon(QPolygonF([
            cls._punto(9, 3, escala), cls._punto(10.6, 7, escala),
            cls._punto(15, 7.2, escala), cls._punto(11.7, 10, escala),
            cls._punto(12.8, 14, escala), cls._punto(9, 11.8, escala),
            cls._punto(5.2, 14, escala), cls._punto(6.3, 10, escala),
            cls._punto(3, 7.2, escala), cls._punto(7.4, 7, escala),
        ]))

    @classmethod
    def _dibujar_repeat(cls, painter: QPainter, escala: float):
        painter.drawPolyline(QPolygonF([
            cls._punto(4, 7, escala), cls._punto(4, 5, escala),
            cls._punto(12, 5, escala), cls._punto(14, 7, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(11.5, 3.5, escala), cls._punto(14, 7, escala),
            cls._punto(10.5, 7, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(14, 11, escala), cls._punto(14, 13, escala),
            cls._punto(6, 13, escala), cls._punto(4, 11, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(6.5, 14.5, escala), cls._punto(4, 11, escala),
            cls._punto(7.5, 11, escala),
        ]))

    @classmethod
    def _dibujar_navigation(cls, painter: QPainter, escala: float):
        painter.drawPolygon(QPolygonF([
            cls._punto(4, 14, escala), cls._punto(9, 3, escala),
            cls._punto(14, 14, escala), cls._punto(9, 11.5, escala),
        ]))

    @classmethod
    def _dibujar_zoom(cls, painter: QPainter, escala: float, con_mas: bool):
        painter.drawEllipse(4 * escala, 4 * escala, 7.5 * escala, 7.5 * escala)
        painter.drawLine(cls._punto(10.5, 10.5, escala), cls._punto(14.5, 14.5, escala))
        painter.drawLine(cls._punto(6.5, 7.75, escala), cls._punto(9, 7.75, escala))
        if con_mas:
            painter.drawLine(cls._punto(7.75, 6.5, escala), cls._punto(7.75, 9, escala))

    @classmethod
    def _dibujar_maximize(cls, painter: QPainter, escala: float):
        painter.drawPolyline(QPolygonF([
            cls._punto(4, 7, escala), cls._punto(4, 4, escala),
            cls._punto(7, 4, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(11, 4, escala), cls._punto(14, 4, escala),
            cls._punto(14, 7, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(14, 11, escala), cls._punto(14, 14, escala),
            cls._punto(11, 14, escala),
        ]))
        painter.drawPolyline(QPolygonF([
            cls._punto(7, 14, escala), cls._punto(4, 14, escala),
            cls._punto(4, 11, escala),
        ]))


class TarjetaLovely(QFrame):
    """Superficie blanca con borde y radio como las cards de Lovely."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("tarjeta_lovely")
        self.setStyleSheet(f"""
            QFrame#tarjeta_lovely {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-radius: 12px;
            }}
        """)


class TituloSeccion(QFrame):
    """Titulo y subtitulo de seccion."""

    def __init__(self, titulo: str, subtitulo: str = "", parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        lbl_titulo = QLabel(titulo)
        lbl_titulo.setStyleSheet(
            f"font-size: {Fuentes.TAMANO_SECCION}px; "
            f"font-weight: 800; color: {Colores.TEXTO_PRIMARIO};"
        )
        layout.addWidget(lbl_titulo)

        if subtitulo:
            lbl_subtitulo = QLabel(subtitulo)
            lbl_subtitulo.setStyleSheet(
                f"font-size: {Fuentes.TAMANO_NORMAL}px; "
                f"color: {Colores.TEXTO_SECUNDARIO};"
            )
            layout.addWidget(lbl_subtitulo)


class LinePill(QLabel):
    """Etiqueta compacta de linea, equivalente al LinePill de Lovely."""

    def __init__(self, identificador: str, color: str, parent=None):
        super().__init__(identificador, parent)
        self.setAlignment(Qt.AlignCenter)
        self.setMinimumWidth(34)
        self.setFixedHeight(24)
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {color};
                color: white;
                border-radius: 6px;
                padding: 2px 9px;
                font-size: 11px;
                font-weight: 900;
            }}
        """)


class StatusBadge(QLabel):
    """Badge de estado con tonos semanticos."""

    COLORES = {
        "success": (Colores.VERDE, Colores.VERDE_FONDO),
        "warning": (Colores.AMBAR, Colores.AMBAR_FONDO),
        "error": (Colores.ROJO, "#fee2e2"),
        "info": (Colores.AZUL, Colores.AZUL_CLARO),
        "neutral": (Colores.TEXTO_SECUNDARIO, Colores.SUPERFICIE_SUAVE),
    }

    def __init__(self, texto: str, tono: str = "neutral", parent=None):
        super().__init__(texto, parent)
        self.setAlignment(Qt.AlignCenter)
        color, fondo = self.COLORES.get(tono, self.COLORES["neutral"])
        self.setStyleSheet(f"""
            QLabel {{
                background-color: {fondo};
                color: {color};
                border-radius: 11px;
                padding: 3px 9px;
                font-size: {Fuentes.TAMANO_PEQUENO}px;
                font-weight: 800;
            }}
        """)


class TarjetaResumen(TarjetaLovely):
    """Tarjeta de metrica principal."""

    def __init__(self, titulo: str, valor: str, detalle: str = "", parent=None):
        super().__init__(parent)
        self.setMinimumHeight(118)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(6)

        lbl_titulo = QLabel(titulo.upper())
        lbl_titulo.setStyleSheet(
            f"color: {Colores.TEXTO_SECUNDARIO}; "
            f"font-size: {Fuentes.TAMANO_PEQUENO}px; "
            "font-weight: 800; letter-spacing: 1px;"
        )
        layout.addWidget(lbl_titulo)

        self._lbl_valor = QLabel(valor)
        self._lbl_valor.setStyleSheet(
            f"color: {Colores.TEXTO_PRIMARIO}; "
            f"font-size: {Fuentes.TAMANO_CARD_VALOR}px; "
            "font-weight: 900;"
        )
        layout.addWidget(self._lbl_valor)

        self._lbl_detalle = QLabel(detalle)
        self._lbl_detalle.setStyleSheet(
            f"color: {Colores.TEXTO_SECUNDARIO}; "
            f"font-size: {Fuentes.TAMANO_PEQUENO}px;"
        )
        layout.addWidget(self._lbl_detalle)

    def actualizar(self, valor: str, detalle: str = ""):
        self._lbl_valor.setText(valor)
        self._lbl_detalle.setText(detalle)

    def actualizar_valor(self, valor: str):
        self._lbl_valor.setText(valor)


class BotonSidebar(QPushButton):
    """Boton de navegacion lateral."""

    def __init__(self, texto: str, icono: str = "", parent=None):
        super().__init__(parent)
        self._icono = icono
        self.setText(texto)
        self.setIconSize(QSize(18, 18))
        self.setFixedHeight(42)
        self.setCursor(Qt.PointingHandCursor)
        self.setCheckable(True)
        self.marcar_activo(False)

    def marcar_activo(self, activo: bool):
        self.setChecked(activo)
        if activo:
            if self._icono:
                self.setIcon(IconosLovely.crear(self._icono, Colores.TEXTO_INVERSO, 18))
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: {Colores.PANEL_LATERAL_ACTIVO};
                    color: {Colores.TEXTO_INVERSO};
                    border-left: 2px solid {Colores.ROJO};
                    border-radius: 10px;
                    padding: 9px 13px;
                    text-align: left;
                    font-weight: 700;
                }}
            """)
        else:
            if self._icono:
                self.setIcon(IconosLovely.crear(self._icono, "#b7c3d4", 18))
            self.setStyleSheet(f"""
                QPushButton {{
                    background-color: transparent;
                    color: #b7c3d4;
                    border: none;
                    border-radius: 10px;
                    padding: 9px 13px;
                    text-align: left;
                    font-weight: 600;
                }}
                QPushButton:hover {{
                    background-color: #1e355a;
                    color: {Colores.TEXTO_INVERSO};
                }}
            """)


class PanelLateral(QFrame):
    """Barra lateral con navegacion tipo Lovely."""

    seccion_cambiada = Signal(int)

    SECCIONES = [
        ("⌂", "Inicio"),
        ("⇧", "Cargar Excel"),
        ("◇", "Mapa de Madrid"),
        ("┆", "Vista Líneas"),
        ("●", "Vista Estaciones"),
        ("⌕", "Consultas"),
        ("◎", "Análisis de Red"),
    ]

    def __init__(self, parent=None):
        super().__init__(parent)
        self._botones = []
        self._construir_ui()

    def _construir_ui(self):
        self.SECCIONES = [
            ("home", "Inicio"),
            ("upload", "Cargar Excel"),
            ("map", "Mapa de Madrid"),
            ("branch", "Vista Líneas"),
            ("pin", "Vista Estaciones"),
            ("search", "Consultas"),
            ("network", "Análisis de Red"),
        ]
        self.setFixedWidth(256)
        self.setStyleSheet(f"""
            PanelLateral {{
                background-color: {Colores.PANEL_LATERAL};
                border-right: 1px solid #20324f;
            }}
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        cabecera_frame = QFrame()
        cabecera_frame.setStyleSheet("""
            QFrame {
                border-bottom: 1px solid #20324f;
            }
        """)
        cabecera_layout = QVBoxLayout(cabecera_frame)
        cabecera_layout.setContentsMargins(20, 24, 20, 18)
        cabecera_layout.setSpacing(12)

        cabecera = QHBoxLayout()
        cabecera.setSpacing(10)
        logo = QLabel("M")
        logo.setAlignment(Qt.AlignCenter)
        logo.setFixedSize(36, 36)
        logo.setStyleSheet(f"""
            background-color: {Colores.ROJO};
            color: {Colores.TEXTO_INVERSO};
            border-radius: 10px;
            font-weight: 900;
            font-size: 16px;
        """)
        cabecera.addWidget(logo)

        textos = QVBoxLayout()
        textos.setSpacing(0)
        titulo = QLabel("MetroGraph")
        titulo.setStyleSheet(
            f"color: {Colores.TEXTO_INVERSO}; font-weight: 900; font-size: 18px;"
        )
        textos.addWidget(titulo)
        ciudad = QLabel("MADRID")
        ciudad.setStyleSheet(
            "color: #93a4ba; font-size: 11px; letter-spacing: 2px;"
        )
        textos.addWidget(ciudad)
        cabecera.addLayout(textos)
        cabecera.addStretch()
        cabecera_layout.addLayout(cabecera)

        subtitulo = QLabel("Red Metro · Análisis de Software")
        subtitulo.setStyleSheet("color: #93a4ba; font-size: 12px;")
        cabecera_layout.addWidget(subtitulo)
        layout.addWidget(cabecera_frame)

        nav = QFrame()
        nav_layout = QVBoxLayout(nav)
        nav_layout.setContentsMargins(13, 13, 13, 13)
        nav_layout.setSpacing(4)

        for indice in range(len(self.SECCIONES)):
            icono, texto = self.SECCIONES[indice]
            boton = BotonSidebar(texto, icono)
            boton.clicked.connect(self._crear_manejador_click(indice))
            self._botones.append(boton)
            nav_layout.addWidget(boton)

        nav_layout.addStretch()
        layout.addWidget(nav, 1)
        pie_frame = QFrame()
        pie_frame.setStyleSheet("""
            QFrame {
                border-top: 1px solid #20324f;
            }
        """)
        pie_layout = QVBoxLayout(pie_frame)
        pie_layout.setContentsMargins(16, 14, 16, 14)
        pie = QLabel("MetroGraph · v0.1")
        pie.setStyleSheet("color: #708099; font-size: 11px;")
        pie_layout.addWidget(pie)
        layout.addWidget(pie_frame)
        self.marcar_seccion(0)

    def _crear_manejador_click(self, indice: int):
        def manejador():
            self.marcar_seccion(indice)
            self.seccion_cambiada.emit(indice)
        return manejador

    def marcar_seccion(self, indice_activo: int):
        for indice in range(len(self._botones)):
            self._botones[indice].marcar_activo(indice == indice_activo)


class BarraSuperior(QFrame):
    """Barra superior con estado del archivo y acciones."""

    cargar_solicitado = Signal()
    tema_cambiado = Signal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self._construir_ui()

    def _construir_ui(self):
        self.setFixedHeight(64)
        self.setStyleSheet(f"""
            BarraSuperior {{
                background-color: {Colores.SUPERFICIE};
                border-bottom: 1px solid {Colores.BORDE_SUAVE};
            }}
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(26, 0, 28, 0)
        layout.setSpacing(12)

        icono_archivo = QLabel()
        icono_archivo.setPixmap(IconosLovely.pixmap("file", Colores.AZUL, 17))
        layout.addWidget(icono_archivo)

        self._lbl_archivo = QLabel("Archivo: sin cargar")
        self._lbl_archivo.setStyleSheet(f"color: {Colores.TEXTO_SECUNDARIO};")
        layout.addWidget(self._lbl_archivo)

        self._lbl_estado = QLabel("Pendiente")
        self._lbl_estado.setAlignment(Qt.AlignCenter)
        self._lbl_estado.setFixedHeight(24)
        self._lbl_estado.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        layout.addWidget(self._lbl_estado)
        layout.addStretch()

        boton = QPushButton("⇧  Cargar Excel")
        boton.setObjectName("boton_rojo")
        boton.setText("Cargar Excel")
        boton.setIcon(IconosLovely.crear("upload", Colores.TEXTO_INVERSO, 16))
        boton.setIconSize(QSize(16, 16))
        boton.setFixedHeight(36)
        boton.clicked.connect(self.cargar_solicitado.emit)
        layout.addWidget(boton)

        self._boton_tema = QPushButton("Oscuro")
        self._boton_tema.setObjectName("boton_claro")
        self._boton_tema.setText("")
        self._boton_tema.setIcon(IconosLovely.crear("moon", Colores.TEXTO_PRIMARIO, 16))
        self._boton_tema.setIconSize(QSize(16, 16))
        self._boton_tema.setFixedSize(36, 36)
        self._boton_tema.clicked.connect(self.tema_cambiado.emit)
        layout.addWidget(self._boton_tema)

        self.actualizar_archivo("", False)

    def actualizar_archivo(self, nombre_archivo: str, validado: bool):
        if nombre_archivo:
            self._lbl_archivo.setText("Archivo:  " + nombre_archivo)
        else:
            self._lbl_archivo.setText("Archivo: sin cargar")

        if validado:
            self._lbl_estado.setText("Validado")
            self._lbl_estado.setStyleSheet(f"""
                background-color: {Colores.VERDE_FONDO};
                color: {Colores.VERDE};
                border-radius: 10px;
                padding-left: 10px;
                padding-right: 10px;
                font-weight: 800;
                font-size: {Fuentes.TAMANO_PEQUENO}px;
            """)
        else:
            self._lbl_estado.setText("Pendiente")
            self._lbl_estado.setStyleSheet(f"""
                background-color: {Colores.SUPERFICIE_SUAVE};
                color: {Colores.TEXTO_SECUNDARIO};
                border-radius: 10px;
                padding-left: 10px;
                padding-right: 10px;
                font-weight: 700;
                font-size: {Fuentes.TAMANO_PEQUENO}px;
            """)

    def actualizar_tema(self, oscuro: bool):
        if oscuro:
            self._boton_tema.setIcon(IconosLovely.crear("sun", Colores.TEXTO_PRIMARIO, 16))
        else:
            self._boton_tema.setIcon(IconosLovely.crear("moon", Colores.TEXTO_PRIMARIO, 16))


class HeroInicio(QFrame):
    """Cabecera principal de inicio."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(270)
        self.setStyleSheet(f"""
            HeroInicio {{
                background: qlineargradient(
                    x1:0, y1:0, x2:1, y2:1,
                    stop:0 #173763, stop:1 #244d84
                );
                border-radius: 16px;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(34, 30, 38, 30)

        texto = QVBoxLayout()
        texto.setSpacing(14)
        eyebrow = QLabel("PROYECTO · DISEÑO DE SOFTWARE")
        eyebrow.setObjectName("eyebrow")
        texto.addWidget(eyebrow)
        titulo = QLabel("Análisis estructural del\nMetro de Madrid")
        titulo.setObjectName("hero_titulo")
        texto.addWidget(titulo)
        subtitulo = QLabel(
            "Lectura de datos en Excel, doble vista de red (Líneas y\n"
            "Estaciones), conversión bidireccional y consultas avanzadas de\n"
            "grafo."
        )
        subtitulo.setObjectName("hero_subtitulo")
        texto.addWidget(subtitulo)
        texto.addStretch()
        layout.addLayout(texto, 1)

        insignia = QLabel("M")
        insignia.setAlignment(Qt.AlignCenter)
        insignia.setFixedSize(48, 48)
        insignia.setStyleSheet(f"""
            background-color: {Colores.ROJO};
            color: {Colores.TEXTO_INVERSO};
            border-radius: 13px;
            font-weight: 900;
            font-size: 25px;
        """)
        layout.addWidget(insignia, 0, Qt.AlignTop | Qt.AlignRight)


class PanelFlujo(TarjetaLovely):
    """Pipeline visual del procesamiento."""

    ICONOS = ["file", "shield", "branch", "pin", "network", "database"]

    PASOS = ["Excel", "Validación", "Líneas", "Estaciones", "RedMetro", "Consultas"]

    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        layout.addWidget(TituloSeccion("Flujo principal", "Pipeline de procesamiento del proyecto"))

        fila = QHBoxLayout()
        fila.setSpacing(10)
        for indice in range(len(self.PASOS)):
            tarjeta = QFrame()
            tarjeta.setMinimumHeight(86)
            tarjeta.setStyleSheet(f"""
                background-color: {Colores.SUPERFICIE_SUAVE};
                border-radius: 10px;
            """)
            tarjeta_layout = QVBoxLayout(tarjeta)
            tarjeta_layout.setAlignment(Qt.AlignCenter)
            icono = QLabel()
            icono.setAlignment(Qt.AlignCenter)
            icono.setFixedSize(38, 38)
            icono.setPixmap(IconosLovely.pixmap(self.ICONOS[indice], Colores.AZUL, 20))
            icono.setStyleSheet(f"""
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-radius: 11px;
                color: {Colores.AZUL};
                font-weight: 900;
            """)
            tarjeta_layout.addWidget(icono, 0, Qt.AlignCenter)
            nombre = QLabel(self.PASOS[indice])
            nombre.setAlignment(Qt.AlignCenter)
            tarjeta_layout.addWidget(nombre)
            fila.addWidget(tarjeta, 1)
            if indice < len(self.PASOS) - 1:
                flecha = QLabel("→")
                flecha.setAlignment(Qt.AlignCenter)
                flecha.setStyleSheet(f"color: {Colores.TEXTO_SECUNDARIO};")
                fila.addWidget(flecha)
        layout.addLayout(fila)


class PanelAviso(TarjetaLovely):
    """Aviso destacado para decisiones de diseño."""

    def __init__(self, titulo: str, texto: str, parent=None):
        super().__init__(parent)
        self.setStyleSheet(f"""
            PanelAviso {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-left: 4px solid {Colores.AMBAR};
                border-radius: 10px;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(16)
        icono = QLabel()
        icono.setFixedSize(28, 28)
        icono.setAlignment(Qt.AlignTop | Qt.AlignHCenter)
        icono.setPixmap(IconosLovely.pixmap("warning", Colores.AMBAR, 22))
        layout.addWidget(icono, 0, Qt.AlignTop)

        contenido = QVBoxLayout()
        contenido.setSpacing(8)
        lbl_titulo = QLabel(titulo)
        lbl_titulo.setStyleSheet(
            f"color: {Colores.TEXTO_PRIMARIO}; font-weight: 800; "
            f"font-size: {Fuentes.TAMANO_SUBTITULO}px;"
        )
        contenido.addWidget(lbl_titulo)
        lbl_texto = QLabel(texto)
        lbl_texto.setWordWrap(True)
        lbl_texto.setObjectName("texto_secundario")
        contenido.addWidget(lbl_texto)
        badges = QHBoxLayout()
        badges.setSpacing(8)
        badges.addWidget(StatusBadge("Diseño tratado", "info"))
        badges.addWidget(StatusBadge("Vecinos persistidos", "success"))
        badges.addStretch()
        contenido.addLayout(badges)
        layout.addLayout(contenido, 1)


class TablaEstilizada(QTableWidget):
    """Tabla con estilo coherente con MetroGraph."""

    def __init__(self, columnas: list, parent=None):
        super().__init__(0, len(columnas), parent)
        self.setHorizontalHeaderLabels(columnas)
        self._configurar()

    def _configurar(self):
        self.setAlternatingRowColors(False)
        self.setSelectionBehavior(QTableWidget.SelectRows)
        self.setSelectionMode(QTableWidget.SingleSelection)
        self.verticalHeader().setVisible(False)
        self.setShowGrid(False)
        self.setEditTriggers(QTableWidget.NoEditTriggers)
        self.verticalHeader().setDefaultSectionSize(38)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        header = self.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(QHeaderView.Stretch)
        header.setDefaultAlignment(Qt.AlignLeft)

    def rellenar(self, filas: list):
        self.setRowCount(0)
        for fila_datos in filas:
            fila = self.rowCount()
            self.insertRow(fila)
            for columna in range(len(fila_datos)):
                item = QTableWidgetItem(str(fila_datos[columna]))
                item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.setItem(fila, columna, item)


class PanelConsulta(TarjetaLovely):
    """Panel con titulo, controles y resultado."""

    def __init__(self, titulo: str, parent=None):
        super().__init__(parent)
        self._layout_principal = QVBoxLayout(self)
        self._layout_principal.setContentsMargins(20, 16, 20, 16)
        self._layout_principal.setSpacing(12)
        lbl_titulo = QLabel(titulo)
        lbl_titulo.setObjectName("subtitulo")
        self._layout_principal.addWidget(lbl_titulo)
        self._layout_controles = QHBoxLayout()
        self._layout_controles.setSpacing(10)
        self._layout_principal.addLayout(self._layout_controles)
        self._txt_resultado = QTextEdit()
        self._txt_resultado.setReadOnly(True)
        self._txt_resultado.setFixedHeight(100)
        self._txt_resultado.setPlaceholderText("El resultado aparecerá aquí...")
        self._layout_principal.addWidget(self._txt_resultado)

    def agregar_control(self, widget):
        self._layout_controles.addWidget(widget)

    def mostrar_resultado(self, texto: str):
        self._txt_resultado.setText(texto)

    def limpiar_resultado(self):
        self._txt_resultado.clear()


class BarraMensajes(QFrame):
    """Barra inferior de feedback."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(46)
        self.setStyleSheet(f"""
            BarraMensajes {{
                background-color: {Colores.SUPERFICIE};
                border-top: 1px solid {Colores.BORDE_SUAVE};
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)
        self._lbl_mensaje = QLabel("Listo. Carga un Excel para comenzar.")
        layout.addWidget(self._lbl_mensaje)

    def mostrar_info(self, mensaje: str):
        self._actualizar(mensaje, Colores.TEXTO_SECUNDARIO)

    def mostrar_exito(self, mensaje: str):
        self._actualizar(mensaje, Colores.VERDE)

    def mostrar_error(self, mensaje: str):
        self._actualizar(mensaje, Colores.ROJO)

    def _actualizar(self, mensaje: str, color: str):
        self._lbl_mensaje.setText(mensaje)
        self._lbl_mensaje.setStyleSheet(
            f"color: {color}; font-size: {Fuentes.TAMANO_PEQUENO}px;"
        )


class MapaEsquematico(QGraphicsView):
    """Mapa proyectado con zoom, arrastre, rutas y Google Maps."""

    estacion_seleccionada = Signal(str)

    ANCHO = 1120
    ALTO = 1040
    MARGEN = 55

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self._items_estaciones = []
        self._ultimo_nivel_detalle = -1
        self.setScene(self._scene)
        self.setMinimumHeight(560)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setRenderHint(QPainter.Antialiasing)
        self.setStyleSheet(f"""
            QGraphicsView {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-radius: 12px;
            }}
        """)

    def dibujar(self, datos_lineas: list, estaciones_compartidas: list, ruta: dict = None):
        self._scene.clear()
        self._items_estaciones = []
        self._ultimo_nivel_detalle = -1
        ruta = ruta or {}
        compartidas = self._crear_set_compartidas(estaciones_compartidas)
        estaciones_ruta = set(ruta.get("estaciones", []))
        aristas_ruta = self._crear_aristas_ruta(ruta)

        if not datos_lineas:
            self._dibujar_mensaje_vacio()
            return

        proyeccion = self._crear_proyeccion(datos_lineas)
        self._dibujar_fondo()
        self._dibujar_lineas(datos_lineas, proyeccion, aristas_ruta)
        self._dibujar_estaciones(datos_lineas, proyeccion, compartidas, estaciones_ruta, ruta)

        self._scene.setSceneRect(0, 0, self.ANCHO, self.ALTO)
        self.fitInView(self._scene.sceneRect(), Qt.KeepAspectRatio)
        self._actualizar_detalle_zoom()

    def zoom_in(self):
        self.scale(1.2, 1.2)
        self._actualizar_detalle_zoom()

    def zoom_out(self):
        self.scale(0.82, 0.82)
        self._actualizar_detalle_zoom()

    def ajustar(self):
        self.fitInView(self._scene.sceneRect(), Qt.KeepAspectRatio)
        self._actualizar_detalle_zoom()

    def wheelEvent(self, event):
        if event.angleDelta().y() > 0:
            self.zoom_in()
        else:
            self.zoom_out()
        event.accept()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._actualizar_detalle_zoom()

    def mousePressEvent(self, event):
        item = self.itemAt(event.position().toPoint())
        if item is not None:
            estacion = item.data(0)
            if estacion:
                self.estacion_seleccionada.emit(estacion)
                self._abrir_google_maps(estacion)
                return
        super().mousePressEvent(event)

    def _actualizar_detalle_zoom(self):
        """Muestra mas estaciones y etiquetas conforme aumenta el zoom."""
        if not self._items_estaciones:
            return

        escala = self.transform().m11()
        if escala < 0.62:
            nivel = 0
        elif escala < 0.82:
            nivel = 1
        elif escala < 1.05:
            nivel = 2
        else:
            nivel = 3

        if nivel == self._ultimo_nivel_detalle:
            return
        self._ultimo_nivel_detalle = nivel

        for dato in self._items_estaciones:
            mostrar_punto = self._debe_mostrar_punto(dato, nivel)
            mostrar_texto = self._debe_mostrar_texto(dato, nivel)
            dato["punto"].setVisible(mostrar_punto)
            dato["texto"].setVisible(mostrar_texto)

    def _debe_mostrar_punto(self, dato: dict, nivel: int) -> bool:
        if dato["en_ruta"] or dato["extremo"]:
            return True
        if nivel == 0:
            return dato["transbordo"] or dato["principal"]
        if nivel == 1:
            return dato["transbordo"] or dato["principal"] or dato["orden"] % 4 == 0
        if nivel == 2:
            return dato["transbordo"] or dato["principal"] or dato["orden"] % 2 == 0
        return True

    def _debe_mostrar_texto(self, dato: dict, nivel: int) -> bool:
        if dato["en_ruta"] or dato["extremo"]:
            return True
        if nivel == 0:
            return dato["hito"]
        if nivel == 1:
            return dato["hito"] or dato["principal"]
        if nivel == 2:
            return dato["principal"] or dato["transbordo"] or dato["orden"] % 7 == 0
        return True

    def _dibujar_fondo(self):
        fondo = self._scene.addRect(
            0,
            0,
            self.ANCHO,
            self.ALTO,
            QPen(Qt.NoPen),
            QBrush(QColor("#ffffff")),
        )
        fondo.setZValue(-20)

        self._dibujar_texto_region("MetroNorte", 500, 115, "#1b3dbb", 18)
        self._dibujar_texto_region("MetroEste", 900, 570, "#f59e0b", 18)
        self._dibujar_texto_region("MetroSur", 190, 940, "#b8b000", 18)
        self._dibujar_texto_region("TFM", 1000, 720, "#c026d3", 20)

        titulo = self._scene.addText("METRO DE MADRID")
        titulo.setDefaultTextColor(QColor(Colores.TEXTO_SECUNDARIO))
        titulo.setFont(QFont("Segoe UI", 13, QFont.Bold))
        titulo.setPos(32, 26)
        titulo.setZValue(10)

    def _dibujar_texto_region(
        self, texto: str, x: float, y: float, color: str, tamano: int
    ):
        item = self._scene.addText(texto)
        item.setDefaultTextColor(QColor(color))
        item.setFont(QFont("Segoe UI", tamano, QFont.Bold))
        item.setPos(x, y)
        item.setOpacity(0.92)
        item.setZValue(-5)

    def _dibujar_lineas(self, datos_lineas: list, proyeccion: dict, aristas_ruta: set):
        hay_ruta = len(aristas_ruta) > 0
        for dato in datos_lineas:
            nombre, estaciones, circular, color, identificador = self._leer_dato_linea(dato)
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            segmentos = self._segmentos_visibles(visibles, circular)
            for estacion_a, estacion_b in segmentos:
                if estacion_a not in proyeccion or estacion_b not in proyeccion:
                    continue
                x1, y1 = proyeccion[estacion_a]
                x2, y2 = proyeccion[estacion_b]
                dx, dy = self._offset_linea(identificador, x1, y1, x2, y2)
                resaltado = self._clave_arista(estacion_a, estacion_b) in aristas_ruta
                self._dibujar_segmento(
                    x1 + dx, y1 + dy, x2 + dx, y2 + dy,
                    color, resaltado, hay_ruta
                )

    def _dibujar_estaciones(
        self, datos_lineas: list, proyeccion: dict, compartidas: set,
        estaciones_ruta: set, ruta: dict
    ):
        estaciones = self._estaciones_unicas(datos_lineas)
        origen = ""
        destino = ""
        ruta_estaciones = ruta.get("estaciones", [])
        if ruta_estaciones:
            origen = ruta_estaciones[0]
            destino = ruta_estaciones[-1]

        for orden in range(len(estaciones)):
            estacion = estaciones[orden]
            if estacion not in proyeccion:
                continue
            x, y = proyeccion[estacion]
            es_transbordo = estacion in compartidas
            en_ruta = estacion in estaciones_ruta
            extremo = estacion == origen or estacion == destino
            coordenada_real = CatalogoLovelyMetro.coordenada_estacion(estacion) is not None
            self._dibujar_estacion(
                estacion, x, y, es_transbordo, en_ruta, extremo,
                coordenada_real, orden
            )

    def _dibujar_segmento(
        self, x1: float, y1: float, x2: float, y2: float,
        color: str, resaltado: bool, hay_ruta: bool
    ):
        color_obj = QColor(color)
        pen = QPen(color_obj)
        if resaltado:
            pen.setWidth(9)
        else:
            pen.setWidth(5)
            if hay_ruta:
                color_obj.setAlpha(78)
                pen.setColor(color_obj)
        pen.setCapStyle(Qt.RoundCap)
        linea = self._scene.addLine(x1, y1, x2, y2, pen)
        if resaltado:
            linea.setZValue(4)
        else:
            linea.setZValue(1)

    def _dibujar_estacion(
        self, estacion: str, x: float, y: float,
        transbordo: bool, en_ruta: bool, extremo: bool,
        coordenada_real: bool, orden: int
    ):
        if extremo:
            radio = 13
            brocha = QBrush(QColor(Colores.ROJO))
            borde = QPen(QColor(Colores.TEXTO_PRIMARIO), 4)
        elif transbordo:
            radio = 9
            brocha = QBrush(QColor("#ffffff"))
            borde = QPen(QColor(Colores.TEXTO_PRIMARIO), 3)
        else:
            radio = 4
            brocha = QBrush(QColor("#ffffff"))
            borde = QPen(QColor(Colores.TEXTO_PRIMARIO), 1)

        if en_ruta:
            z = 8
            opacidad = 1.0
        else:
            z = 4
            opacidad = 0.74

        punto = self._scene.addEllipse(
            x - radio, y - radio, radio * 2, radio * 2, borde, brocha
        )
        punto.setData(0, estacion)
        punto.setToolTip(estacion + " - abrir en Google Maps")
        punto.setZValue(z)
        punto.setOpacity(opacidad)

        texto = self._scene.addText(self._abreviar(estacion))
        texto.setData(0, estacion)
        texto.setToolTip(estacion + " - abrir en Google Maps")
        texto.setDefaultTextColor(QColor(Colores.TEXTO_PRIMARIO))
        if extremo:
            texto.setFont(QFont("Segoe UI", 8, QFont.Bold))
        elif transbordo:
            texto.setFont(QFont("Segoe UI", 7, QFont.Bold))
        else:
            texto.setFont(QFont("Segoe UI", 6))
        texto.setPos(x + 10, y - 12)
        texto.setZValue(z + 1)
        texto.setOpacity(opacidad)
        self._items_estaciones.append({
            "punto": punto,
            "texto": texto,
            "transbordo": transbordo,
            "en_ruta": en_ruta,
            "extremo": extremo,
            "coordenada_real": coordenada_real,
            "principal": self._es_estacion_principal(estacion),
            "hito": self._es_estacion_hito(estacion),
            "orden": orden,
        })

    def _dibujar_mensaje_vacio(self):
        texto = self._scene.addText("Carga un Excel para visualizar el mapa.")
        texto.setDefaultTextColor(QColor(Colores.TEXTO_SECUNDARIO))
        texto.setPos(28, 28)

    def _crear_proyeccion(self, datos_lineas: list) -> dict:
        proyeccion = {}
        anclas = self._anclas_esquematicas()

        for dato in datos_lineas:
            nombre, estaciones, circular, color, identificador = self._leer_dato_linea(
                dato
            )
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            if not visibles:
                continue

            puntos = self._puntos_linea_esquematica(identificador)
            self._proyectar_linea_en_esquema(visibles, puntos, anclas, proyeccion)

        self._aplicar_anclas_compartidas(proyeccion, anclas)
        return proyeccion

    def _proyectar_linea_en_esquema(
        self, estaciones: list, puntos: list, anclas: dict, proyeccion: dict
    ):
        if len(estaciones) == 1:
            estacion = estaciones[0]
            if estacion in anclas:
                proyeccion[estacion] = anclas[estacion]
            else:
                proyeccion[estacion] = puntos[0]
            return

        for indice in range(len(estaciones)):
            estacion = estaciones[indice]
            if estacion in anclas:
                proyeccion[estacion] = anclas[estacion]
            elif estacion not in proyeccion:
                factor = indice / (len(estaciones) - 1)
                proyeccion[estacion] = self._punto_en_polilinea(puntos, factor)

    def _aplicar_anclas_compartidas(self, proyeccion: dict, anclas: dict):
        for estacion in anclas:
            if estacion in proyeccion:
                proyeccion[estacion] = anclas[estacion]

    def _punto_en_polilinea(self, puntos: list, factor: float):
        if factor <= 0:
            return puntos[0]
        if factor >= 1:
            return puntos[-1]

        longitudes = []
        total = 0.0
        for indice in range(len(puntos) - 1):
            x1, y1 = puntos[indice]
            x2, y2 = puntos[indice + 1]
            longitud = math.hypot(x2 - x1, y2 - y1)
            longitudes.append(longitud)
            total += longitud

        distancia = total * factor
        acumulado = 0.0
        for indice in range(len(longitudes)):
            longitud = longitudes[indice]
            if acumulado + longitud >= distancia:
                tramo_factor = 0.0
                if longitud > 0:
                    tramo_factor = (distancia - acumulado) / longitud
                x1, y1 = puntos[indice]
                x2, y2 = puntos[indice + 1]
                return (
                    x1 + (x2 - x1) * tramo_factor,
                    y1 + (y2 - y1) * tramo_factor,
                )
            acumulado += longitud
        return puntos[-1]

    def _puntos_linea_esquematica(self, identificador: str) -> list:
        rutas = {
            "L1": [(690, 210), (610, 315), (610, 480), (575, 635), (610, 760), (900, 900)],
            "L2": [(1000, 600), (720, 560), (560, 600), (430, 600), (220, 600), (55, 535)],
            "L3": [(450, 980), (535, 820), (530, 650), (455, 565), (360, 500)],
            "L4": [(360, 570), (455, 510), (570, 480), (710, 430), (710, 320), (620, 295)],
            "L5": [(1060, 340), (760, 430), (660, 520), (560, 590), (500, 635), (375, 650), (240, 740)],
            "L6": [(360, 500), (300, 610), (350, 760), (500, 810), (650, 740), (745, 600), (710, 430), (560, 405), (360, 500)],
            "L7": [(1040, 520), (875, 520), (710, 460), (410, 460), (410, 240)],
            "L8": [(560, 405), (640, 320), (820, 320), (1060, 320)],
            "L9": [(450, 210), (450, 345), (710, 460), (870, 540), (1080, 825)],
            "L10": [(760, 60), (690, 145), (650, 260), (560, 405), (470, 580), (335, 700), (170, 930)],
            "L11": [(410, 710), (335, 820), (250, 900)],
            "L12": [(170, 930), (260, 1010), (435, 1015), (620, 945), (560, 860), (370, 850), (170, 930)],
            "ML1": [(620, 295), (650, 210), (760, 180)],
            "ML2": [(250, 800), (140, 690), (120, 560)],
            "ML3": [(250, 800), (85, 860), (50, 980)],
            "R": [(375, 650), (335, 700)],
        }
        if identificador in rutas:
            return rutas[identificador]
        return [(80, 120), (self.ANCHO - 80, self.ALTO - 120)]

    def _anclas_esquematicas(self) -> dict:
        return {
            "Pinar de Chamartín": (620, 295),
            "Pinar de ChamartÃ­n": (620, 295),
            "Chamartín": (650, 320),
            "ChamartÃ­n": (650, 320),
            "Cuatro Caminos": (560, 405),
            "Nuevos Ministerios": (560, 405),
            "Tribunal": (540, 520),
            "Gran Vía": (540, 585),
            "Gran VÃ­a": (540, 585),
            "Sol": (530, 635),
            "Callao": (500, 635),
            "Ópera": (375, 650),
            "Ã“pera": (375, 650),
            "Plaza de España": (470, 580),
            "Plaza de EspaÃ±a": (470, 580),
            "Argüelles": (360, 570),
            "ArgÃ¼elles": (360, 570),
            "Moncloa": (360, 500),
            "Príncipe Pío": (335, 700),
            "PrÃ­ncipe PÃ­o": (335, 700),
            "Casa de Campo": (240, 740),
            "Colonia Jardín": (250, 800),
            "Colonia JardÃ­n": (250, 800),
            "Puerta del Sur": (170, 930),
            "El Casar": (450, 980),
            "Legazpi": (500, 810),
            "Pacífico": (650, 740),
            "PacÃ­fico": (650, 740),
            "Atocha – Renfe": (610, 720),
            "Atocha â€“ Renfe": (610, 720),
            "Atocha": (610, 720),
            "Diego de León": (745, 600),
            "Diego de LeÃ³n": (745, 600),
            "Avenida de América": (710, 430),
            "Avenida de AmÃ©rica": (710, 430),
            "Alonso Martínez": (650, 520),
            "Alonso MartÃ­nez": (650, 520),
            "Goya": (760, 560),
            "Príncipe de Vergara": (785, 560),
            "PrÃ­ncipe de Vergara": (785, 560),
            "Pueblo Nuevo": (875, 520),
            "Colombia": (735, 320),
            "Mar de Cristal": (875, 320),
            "Aeropuerto T1-T2-T3": (1060, 340),
            "Aeropuerto T4": (1080, 300),
            "Hospital Infanta Sofía": (760, 60),
            "Hospital Infanta SofÃ­a": (760, 60),
            "Las Tablas": (760, 180),
            "Pitis": (410, 240),
            "Paco de Lucía": (450, 210),
            "Paco de LucÃ­a": (450, 210),
            "Arganda del Rey": (1080, 825),
            "Valdecarros": (900, 900),
            "Las Rosas": (1000, 600),
            "Hospital del Henares": (1040, 520),
            "La Fortuna": (250, 900),
            "Estación de Aravaca": (120, 560),
            "EstaciÃ³n de Aravaca": (120, 560),
            "Puerta de Boadilla": (50, 980),
        }

    def _completar_proyeccion_faltante(self, datos_lineas: list, proyeccion: dict):
        """Coloca estaciones del Excel sin coordenadas usando interpolacion."""
        for indice_linea in range(len(datos_lineas)):
            nombre, estaciones, circular, color, identificador = self._leer_dato_linea(
                datos_lineas[indice_linea]
            )
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            total = len(visibles)
            for indice_estacion in range(total):
                estacion = visibles[indice_estacion]
                if estacion in proyeccion:
                    continue

                posicion = self._interpolar_posicion(
                    visibles, indice_estacion, proyeccion
                )
                if posicion is None:
                    posicion = self._posicion_fallback(
                        indice_linea, indice_estacion, total
                    )
                proyeccion[estacion] = posicion

    def _interpolar_posicion(self, estaciones: list, indice: int, proyeccion: dict):
        anterior = -1
        actual = indice - 1
        while actual >= 0:
            if estaciones[actual] in proyeccion:
                anterior = actual
                break
            actual -= 1

        siguiente = -1
        actual = indice + 1
        while actual < len(estaciones):
            if estaciones[actual] in proyeccion:
                siguiente = actual
                break
            actual += 1

        if anterior >= 0 and siguiente >= 0:
            x1, y1 = proyeccion[estaciones[anterior]]
            x2, y2 = proyeccion[estaciones[siguiente]]
            factor = (indice - anterior) / (siguiente - anterior)
            return (
                x1 + (x2 - x1) * factor,
                y1 + (y2 - y1) * factor,
            )

        if anterior >= 0:
            x1, y1 = proyeccion[estaciones[anterior]]
            paso = indice - anterior
            return self._limitar_posicion(x1 + 42 * paso, y1 + 18 * paso)

        if siguiente >= 0:
            x2, y2 = proyeccion[estaciones[siguiente]]
            paso = siguiente - indice
            return self._limitar_posicion(x2 - 42 * paso, y2 - 18 * paso)

        return None

    def _posicion_fallback(self, indice_linea: int, indice_estacion: int, total: int):
        if total <= 1:
            total = 2
        columnas = total - 1
        x = self.MARGEN + (indice_estacion / columnas) * (self.ANCHO - 2 * self.MARGEN)
        y = self.MARGEN + 28 * indice_linea
        if y > self.ALTO - self.MARGEN:
            y = self.MARGEN + (y % (self.ALTO - 2 * self.MARGEN))
        return self._limitar_posicion(x, y)

    def _limitar_posicion(self, x: float, y: float):
        min_x = self.MARGEN * 0.5
        max_x = self.ANCHO - self.MARGEN * 0.5
        min_y = self.MARGEN * 0.5
        max_y = self.ALTO - self.MARGEN * 0.5
        if x < min_x:
            x = min_x
        if x > max_x:
            x = max_x
        if y < min_y:
            y = min_y
        if y > max_y:
            y = max_y
        return (x, y)

    def _leer_dato_linea(self, dato):
        if isinstance(dato, dict):
            return (
                dato["nombre_original"],
                dato["estaciones"],
                dato["circular"],
                dato["color"],
                dato["id"],
            )

        nombre, estaciones, circular = dato
        return (
            nombre,
            estaciones,
            circular,
            CatalogoLovelyMetro.color_linea(nombre),
            CatalogoLovelyMetro.id_linea(nombre),
        )

    def _segmentos_visibles(self, estaciones: list, circular: bool) -> list:
        segmentos = []
        for indice in range(len(estaciones) - 1):
            segmentos.append((estaciones[indice], estaciones[indice + 1]))
        if circular and len(estaciones) > 2:
            segmentos.append((estaciones[-1], estaciones[0]))
        return segmentos

    def _offset_linea(
        self, identificador: str, x1: float, y1: float, x2: float, y2: float
    ):
        dx = x2 - x1
        dy = y2 - y1
        longitud = math.hypot(dx, dy)
        if longitud == 0:
            return (0, 0)

        perpendicular_x = -dy / longitud
        perpendicular_y = dx / longitud
        indice = self._indice_linea(identificador)
        desplazamiento = (indice - 5) * 2.0
        return (perpendicular_x * desplazamiento, perpendicular_y * desplazamiento)

    def _indice_linea(self, identificador: str) -> int:
        if identificador.startswith("L") and identificador[1:].isdigit():
            return int(identificador[1:]) - 1
        if identificador.startswith("ML") and identificador[2:].isdigit():
            return 10 + int(identificador[2:])
        if identificador == "R":
            return 15
        return 16

    def _es_estacion_principal(self, estacion: str) -> bool:
        principales = {
            "Sol", "Gran Vía", "Gran VÃ­a", "Callao", "Ópera", "Ã“pera",
            "Príncipe Pío", "PrÃ­ncipe PÃ­o", "Moncloa", "Argüelles",
            "ArgÃ¼elles", "Cuatro Caminos", "Nuevos Ministerios",
            "Chamartín", "ChamartÃ­n", "Pinar de Chamartín",
            "Pinar de ChamartÃ­n", "Avenida de América", "Avenida de AmÃ©rica",
            "Diego de León", "Diego de LeÃ³n", "Legazpi", "Pacífico",
            "PacÃ­fico", "Atocha", "Atocha – Renfe", "Atocha â€“ Renfe",
            "Plaza de España", "Plaza de EspaÃ±a", "Puerta del Sur",
            "El Casar", "Aeropuerto T1-T2-T3", "Aeropuerto T4",
            "Hospital Infanta Sofía", "Hospital Infanta SofÃ­a",
            "Las Rosas", "Hospital del Henares", "Valdecarros",
            "Arganda del Rey", "Pitis", "Paco de Lucía", "Paco de LucÃ­a",
            "La Fortuna", "Casa de Campo", "Colonia Jardín",
            "Colonia JardÃ­n",
        }
        return estacion in principales

    def _es_estacion_hito(self, estacion: str) -> bool:
        hitos = {
            "Sol", "Nuevos Ministerios", "Chamartín", "ChamartÃ­n",
            "Cuatro Caminos", "Moncloa", "Príncipe Pío", "PrÃ­ncipe PÃ­o",
            "Avenida de América", "Avenida de AmÃ©rica", "Aeropuerto T1-T2-T3",
            "Hospital Infanta Sofía", "Hospital Infanta SofÃ­a",
            "Puerta del Sur", "El Casar", "Valdecarros",
            "Arganda del Rey", "Pitis", "Paco de Lucía", "Paco de LucÃ­a",
            "Hospital del Henares", "Las Rosas", "La Fortuna",
        }
        return estacion in hitos

    def _estaciones_unicas(self, datos_lineas: list) -> list:
        conjunto = set()
        for dato in datos_lineas:
            nombre, estaciones, circular, color, identificador = self._leer_dato_linea(dato)
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            for estacion in visibles:
                conjunto.add(estacion)
        resultado = list(conjunto)
        resultado.sort()
        return resultado

    def _crear_set_compartidas(self, estaciones_compartidas: list) -> set:
        resultado = set()
        for estacion, cantidad, lineas in estaciones_compartidas:
            resultado.add(estacion)
        return resultado

    def _crear_aristas_ruta(self, ruta: dict) -> set:
        aristas = set()
        estaciones = ruta.get("estaciones", [])
        for indice in range(len(estaciones) - 1):
            aristas.add(self._clave_arista(estaciones[indice], estaciones[indice + 1]))
        return aristas

    def _clave_arista(self, estacion_a: str, estacion_b: str) -> str:
        nombres = [estacion_a, estacion_b]
        nombres.sort()
        return "|".join(nombres)

    def _abrir_google_maps(self, estacion: str):
        coordenada = CatalogoLovelyMetro.coordenada_estacion(estacion)
        if coordenada is None:
            consulta = "Estación de Metro " + estacion + ", Madrid"
        else:
            consulta = str(coordenada[0]) + "," + str(coordenada[1]) + " Metro " + estacion

        url = "https://www.google.com/maps/search/?api=1&query="
        QDesktopServices.openUrl(QUrl(url + consulta.replace(" ", "%20")))

    def _abreviar(self, texto: str) -> str:
        if len(texto) <= 20:
            return texto
        return texto[:19] + "."


class PanelMapaLovely(QFrame):
    """Contenedor de mapa con controles superpuestos como en la vista Lovely."""

    def __init__(self, mapa, parent=None):
        super().__init__(parent)
        self._mapa = mapa
        self._construir_ui()

    def _construir_ui(self):
        self.setMinimumHeight(720)
        self.setStyleSheet(f"""
            PanelMapaLovely {{
                background: qlineargradient(
                    x1:0, y1:0, x2:0, y2:1,
                    stop:0 #f1f6fb, stop:1 #dce5ef
                );
                border-radius: 12px;
            }}
        """)

        self._mapa.setParent(self)
        self._mapa.setStyleSheet("""
            QGraphicsView {
                background: transparent;
                border: none;
            }
        """)

        self._panel_controles = QFrame(self)
        self._panel_controles.setStyleSheet(f"""
            QFrame {{
                background-color: rgba(255, 255, 255, 232);
                border: 1px solid {Colores.BORDE};
                border-radius: 10px;
            }}
            QPushButton {{
                background-color: transparent;
                border: none;
                border-radius: 7px;
                padding: 0;
            }}
            QPushButton:hover {{
                background-color: {Colores.SUPERFICIE_SUAVE};
            }}
        """)
        controles_layout = QVBoxLayout(self._panel_controles)
        controles_layout.setContentsMargins(4, 4, 4, 4)
        controles_layout.setSpacing(2)
        controles_layout.addWidget(self._crear_boton_control("zoom_in", "Acercar", self._accion_zoom_in))
        controles_layout.addWidget(self._crear_boton_control("zoom_out", "Alejar", self._accion_zoom_out))
        controles_layout.addWidget(self._crear_boton_control("maximize", "Ajustar", self._accion_ajustar))

        self._ayuda = QLabel("Rueda = zoom · Arrastrar = mover · Click estación = Google Maps", self)
        self._ayuda.setStyleSheet(f"""
            QLabel {{
                background-color: rgba(255, 255, 255, 232);
                color: {Colores.TEXTO_SECUNDARIO};
                border: 1px solid {Colores.BORDE};
                border-radius: 7px;
                padding: 7px 10px;
                font-size: 11px;
            }}
        """)

    def _crear_boton_control(self, icono: str, tooltip: str, accion) -> QPushButton:
        boton = QPushButton()
        boton.setFixedSize(32, 32)
        boton.setToolTip(tooltip)
        boton.setIcon(IconosLovely.crear(icono, Colores.TEXTO_PRIMARIO, 16))
        boton.setIconSize(QSize(16, 16))
        boton.clicked.connect(accion)
        return boton

    def _accion_zoom_in(self, checked=False):
        self._mapa.zoom_in()

    def _accion_zoom_out(self, checked=False):
        self._mapa.zoom_out()

    def _accion_ajustar(self, checked=False):
        self._mapa.ajustar()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._mapa.setGeometry(0, 0, self.width(), self.height())
        self._panel_controles.adjustSize()
        self._panel_controles.move(12, 12)
        self._ayuda.adjustSize()
        self._ayuda.move(self.width() - self._ayuda.width() - 12, 12)
        self._panel_controles.raise_()
        self._ayuda.raise_()


class GrafoRed(QGraphicsView):
    """Visualizacion circular del grafo para Analisis de Red."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self.setMinimumHeight(400)
        self.setRenderHint(QPainter.Antialiasing)
        self.setStyleSheet(f"""
            QGraphicsView {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-radius: 10px;
            }}
        """)

    def dibujar(self, datos_lineas: list, estaciones_compartidas: list):
        self._scene.clear()
        if not datos_lineas:
            texto = self._scene.addText("Carga un Excel para visualizar el grafo.")
            texto.setDefaultTextColor(QColor(Colores.TEXTO_SECUNDARIO))
            texto.setPos(24, 24)
            return

        estaciones = self._obtener_estaciones(datos_lineas)
        posiciones = self._calcular_posiciones(estaciones)
        compartidas = self._crear_set_compartidas(estaciones_compartidas)

        for dato in datos_lineas:
            nombre_linea, lista_estaciones, circular = self._leer_dato_linea(dato)
            color = CatalogoLovelyMetro.color_linea(nombre_linea)
            visibles = CatalogoLovelyMetro.estaciones_visibles(lista_estaciones, circular)
            for indice in range(len(visibles) - 1):
                self._dibujar_arista(
                    posiciones, visibles[indice], visibles[indice + 1], color
                )
            if circular and len(visibles) > 2:
                self._dibujar_arista(posiciones, visibles[-1], visibles[0], color)

        for estacion in estaciones:
            x, y = posiciones[estacion]
            if estacion in compartidas:
                radio = 9
            else:
                radio = 6
            self._scene.addEllipse(
                x - radio,
                y - radio,
                radio * 2,
                radio * 2,
                QPen(QColor(Colores.AZUL), 2),
                QBrush(QColor(Colores.SUPERFICIE)),
            )
            etiqueta = self._scene.addText(self._abreviar(estacion))
            etiqueta.setDefaultTextColor(QColor(Colores.TEXTO_PRIMARIO))
            etiqueta.setFont(QFont("Segoe UI", 8))
            etiqueta.setPos(x + 8, y - 10)

        self._scene.setSceneRect(0, 0, 620, 430)
        self.fitInView(self._scene.sceneRect(), Qt.KeepAspectRatio)

    def _leer_dato_linea(self, dato):
        if isinstance(dato, dict):
            return (dato["nombre_original"], dato["estaciones"], dato["circular"])
        return dato

    def _obtener_estaciones(self, datos_lineas: list) -> list:
        conjunto = set()
        for dato in datos_lineas:
            nombre_linea, estaciones, circular = self._leer_dato_linea(dato)
            visibles = CatalogoLovelyMetro.estaciones_visibles(estaciones, circular)
            for estacion in visibles:
                conjunto.add(estacion)
        resultado = list(conjunto)
        resultado.sort()
        return resultado

    def _calcular_posiciones(self, estaciones: list) -> dict:
        posiciones = {}
        centro_x = 310
        centro_y = 210
        radio = 165
        total = len(estaciones)
        if total == 0:
            return posiciones
        for indice in range(total):
            angulo = indice / total * math.pi * 2
            posiciones[estaciones[indice]] = (
                centro_x + radio * math.cos(angulo),
                centro_y + radio * math.sin(angulo),
            )
        return posiciones

    def _crear_set_compartidas(self, estaciones_compartidas: list) -> set:
        resultado = set()
        for estacion, cantidad, lineas in estaciones_compartidas:
            resultado.add(estacion)
        return resultado

    def _dibujar_arista(
        self, posiciones: dict, estacion_a: str, estacion_b: str, color: str
    ):
        if estacion_a not in posiciones or estacion_b not in posiciones:
            return
        x1, y1 = posiciones[estacion_a]
        x2, y2 = posiciones[estacion_b]
        pen = QPen(QColor(color), 2)
        pen.setCapStyle(Qt.RoundCap)
        self._scene.addLine(x1, y1, x2, y2, pen)

    def _abreviar(self, texto: str) -> str:
        if len(texto) <= 18:
            return texto
        return texto[:17] + "."
