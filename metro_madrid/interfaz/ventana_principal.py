# ============================================================================
# ventana_principal.py - Ventana principal MetroGraph
# ============================================================================

import os

from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QStackedWidget,
    QLabel, QPushButton, QFileDialog, QComboBox, QScrollArea,
    QGridLayout, QFrame, QLineEdit, QSizePolicy,
)
from PySide6.QtCore import Qt, QSize

from aplicacion.catalogo_lovely import CatalogoLovelyMetro
from aplicacion.controlador import Controlador
from interfaz.estilos import Colores, Fuentes, obtener_hoja_estilos_global
from interfaz.componentes import (
    TarjetaResumen, PanelLateral, TablaEstilizada, BarraMensajes,
    BarraSuperior, HeroInicio, PanelFlujo, PanelAviso, MapaEsquematico,
    PanelMapaLovely, GrafoRed, TarjetaLovely, TituloSeccion, LinePill,
    StatusBadge, IconosLovely,
)


class VentanaPrincipal(QMainWindow):
    """Ventana principal con las vistas del proyecto Lovely."""

    def __init__(self):
        super().__init__()
        self._controlador = Controlador()
        self._datos_estaciones_completos = []
        self._estacion_vecinos_actual = ""
        self._botones_linea_vista = []
        self._linea_vista_actual = ""
        self._ruta_mapa_actual = {}
        self._oscuro = False
        self._configurar_ventana()
        self._construir_ui()
        self.setStyleSheet(obtener_hoja_estilos_global())
        self._cargar_excel_por_defecto()

    # ================================================================== #
    #  Configuracion general
    # ================================================================== #

    def _configurar_ventana(self):
        self.setWindowTitle("MetroGraph - Madrid")
        self.setMinimumSize(1180, 720)
        self.resize(1360, 820)

    def _construir_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        raiz = QVBoxLayout(central)
        raiz.setContentsMargins(0, 0, 0, 0)
        raiz.setSpacing(0)

        zona = QHBoxLayout()
        zona.setContentsMargins(0, 0, 0, 0)
        zona.setSpacing(0)

        self._panel_lateral = PanelLateral()
        self._panel_lateral.seccion_cambiada.connect(self._cambiar_seccion)
        zona.addWidget(self._panel_lateral)

        contenido = QVBoxLayout()
        contenido.setContentsMargins(0, 0, 0, 0)
        contenido.setSpacing(0)

        self._barra_superior = BarraSuperior()
        self._barra_superior.cargar_solicitado.connect(self._accion_cargar_excel)
        self._barra_superior.tema_cambiado.connect(self._accion_cambiar_tema)
        contenido.addWidget(self._barra_superior)

        self._stack = QStackedWidget()
        self._stack.addWidget(self._crear_pagina_inicio())
        self._stack.addWidget(self._crear_pagina_carga())
        self._stack.addWidget(self._crear_pagina_mapa())
        self._stack.addWidget(self._crear_pagina_lineas())
        self._stack.addWidget(self._crear_pagina_estaciones())
        self._stack.addWidget(self._crear_pagina_consultas())
        self._stack.addWidget(self._crear_pagina_analisis())
        contenido.addWidget(self._stack, 1)

        zona.addLayout(contenido, 1)
        raiz.addLayout(zona, 1)

        self._barra_mensajes = BarraMensajes()
        raiz.addWidget(self._barra_mensajes)

    def _crear_scroll(self) -> tuple:
        pagina = QWidget()
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)

        envoltorio = QWidget()
        envoltorio_layout = QHBoxLayout(envoltorio)
        envoltorio_layout.setContentsMargins(0, 0, 0, 0)
        envoltorio_layout.setSpacing(0)

        contenedor = QWidget()
        contenedor.setFixedWidth(1280)
        contenedor.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        layout = QVBoxLayout(contenedor)
        layout.setContentsMargins(32, 32, 32, 32)
        layout.setSpacing(24)
        envoltorio_layout.addWidget(contenedor, 1, Qt.AlignHCenter | Qt.AlignTop)
        scroll.setWidget(envoltorio)

        layout_pagina = QVBoxLayout(pagina)
        layout_pagina.setContentsMargins(0, 0, 0, 0)
        layout_pagina.addWidget(scroll)
        return pagina, layout

    def _cambiar_seccion(self, indice: int):
        self._stack.setCurrentIndex(indice)
        if indice == 2:
            self._actualizar_mapa()
        if indice == 6:
            self._actualizar_analisis()

    # ================================================================== #
    #  Paginas
    # ================================================================== #

    def _crear_pagina_inicio(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(HeroInicio())

        grid = QGridLayout()
        grid.setSpacing(16)
        self._tarjeta_lineas = TarjetaResumen("Líneas cargadas", "-", "Activas")
        self._tarjeta_estaciones = TarjetaResumen(
            "Estaciones únicas", "-", "Normalizadas"
        )
        self._tarjeta_compartidas = TarjetaResumen(
            "Estaciones compartidas", "-", "Transbordos"
        )
        self._tarjeta_conexo = TarjetaResumen("Conectividad", "-", "Pendiente")
        grid.addWidget(self._tarjeta_lineas, 0, 0)
        grid.addWidget(self._tarjeta_estaciones, 0, 1)
        grid.addWidget(self._tarjeta_compartidas, 0, 2)
        grid.addWidget(self._tarjeta_conexo, 0, 3)
        layout.addLayout(grid)

        layout.addWidget(PanelFlujo())

        aviso = PanelAviso(
            "Ambigüedad Estaciones → Líneas",
            "La conversión inversa requiere conservar los vecinos por línea "
            "en cada estación. Sin ese dato, el orden interno de cada línea "
            "no puede reconstruirse de forma única."
        )
        layout.addWidget(aviso)
        layout.addStretch()
        return pagina

    def _crear_pagina_carga(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(TituloSeccion(
            "Cargar Excel",
            "Importa la hoja con líneas y estaciones del Metro de Madrid"
        ))

        grid = QGridLayout()
        grid.setSpacing(24)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)

        izquierda = QWidget()
        izquierda_layout = QVBoxLayout(izquierda)
        izquierda_layout.setContentsMargins(0, 0, 0, 0)
        izquierda_layout.setSpacing(24)

        carga = QFrame()
        carga.setStyleSheet(f"""
            QFrame {{
                background-color: {Colores.SUPERFICIE_SUAVE};
                border: 2px dashed {Colores.BORDE};
                border-radius: 14px;
            }}
        """)
        carga_layout = QVBoxLayout(carga)
        carga_layout.setContentsMargins(36, 34, 36, 34)
        carga_layout.setSpacing(12)
        carga_layout.setAlignment(Qt.AlignCenter)
        icono = QLabel("⇧")
        icono.setAlignment(Qt.AlignCenter)
        icono.setFixedSize(56, 56)
        icono.setText("")
        icono.setPixmap(IconosLovely.pixmap("upload", Colores.ROJO, 28))
        icono.setStyleSheet(f"""
            background-color: #fde8ec;
            color: {Colores.ROJO};
            border-radius: 28px;
            font-size: 28px;
            font-weight: 900;
        """)
        carga_layout.addWidget(icono, 0, Qt.AlignCenter)
        titulo_carga = QLabel("Arrastra tu archivo .xlsx aquí")
        titulo_carga.setAlignment(Qt.AlignCenter)
        titulo_carga.setStyleSheet("font-size: 18px; font-weight: 800;")
        carga_layout.addWidget(titulo_carga)
        texto_carga = QLabel("o haz clic para seleccionar — máx. 10 MB")
        texto_carga.setAlignment(Qt.AlignCenter)
        texto_carga.setObjectName("texto_secundario")
        carga_layout.addWidget(texto_carga)
        boton = QPushButton("Seleccionar archivo")
        boton.setObjectName("boton_rojo")
        boton.setIcon(IconosLovely.crear("file", Colores.TEXTO_INVERSO, 16))
        boton.setIconSize(QSize(16, 16))
        boton.clicked.connect(self._accion_cargar_excel)
        carga_layout.addWidget(boton, 0, Qt.AlignCenter)
        izquierda_layout.addWidget(carga)

        preview = TarjetaLovely()
        preview_layout = QVBoxLayout(preview)
        preview_layout.setContentsMargins(20, 20, 20, 20)
        preview_layout.setSpacing(14)
        preview_layout.addWidget(TituloSeccion(
            "Previsualización",
            "Archivo Excel · hoja Líneas"
        ))
        self._tabla_dashboard = TablaEstilizada([
            "Línea", "Conteo declarado", "Conteo detectado", "Estado"
        ])
        self._tabla_dashboard.setMinimumHeight(330)
        preview_layout.addWidget(self._tabla_dashboard)
        fila_botones = QHBoxLayout()
        fila_botones.setSpacing(10)
        btn_validar = QPushButton("Validar")
        btn_red = QPushButton("Crear RedMetro")
        btn_red.setObjectName("boton_secundario")
        btn_limpiar = QPushButton("Limpiar")
        btn_limpiar.setObjectName("boton_claro")
        fila_botones.addWidget(btn_validar)
        fila_botones.addWidget(btn_red)
        fila_botones.addWidget(btn_limpiar)
        fila_botones.addStretch()
        preview_layout.addLayout(fila_botones)
        self._lbl_resultado_carga = QLabel("")
        self._lbl_resultado_carga.setObjectName("texto_secundario")
        self._lbl_resultado_carga.setWordWrap(True)
        preview_layout.addWidget(self._lbl_resultado_carga)
        izquierda_layout.addWidget(preview)

        grid.addWidget(izquierda, 0, 0, 1, 2)

        validaciones = TarjetaLovely()
        validaciones_layout = QVBoxLayout(validaciones)
        validaciones_layout.setContentsMargins(20, 20, 20, 20)
        validaciones_layout.setSpacing(14)
        validaciones_layout.addWidget(TituloSeccion("Validaciones"))
        textos = [
            ("✓", "Datos no vacíos", "success"),
            ("✓", "Conteos declarados = detectados", "success"),
            ("✓", "Sin duplicados anómalos", "success"),
            ("✓", "Líneas existentes en catálogo", "success"),
            ("!", "Estaciones normalizadas (acentos, mayúsc.)", "warning"),
        ]
        for simbolo, texto, tono in textos:
            fila = QHBoxLayout()
            badge = StatusBadge(simbolo, tono)
            fila.addWidget(badge)
            lbl = QLabel(texto)
            lbl.setWordWrap(True)
            fila.addWidget(lbl, 1)
            validaciones_layout.addLayout(fila)
        self._lbl_archivo_carga = QLabel("Sin archivo validado")
        self._lbl_archivo_carga.setObjectName("texto_secundario")
        self._lbl_archivo_carga.setWordWrap(True)
        self._lbl_archivo_carga.setStyleSheet(f"""
            background-color: {Colores.SUPERFICIE_SUAVE};
            color: {Colores.TEXTO_SECUNDARIO};
            border-radius: 8px;
            padding: 12px;
            font-size: {Fuentes.TAMANO_PEQUENO}px;
        """)
        validaciones_layout.addSpacing(10)
        validaciones_layout.addWidget(self._lbl_archivo_carga)
        validaciones_layout.addStretch()
        grid.addWidget(validaciones, 0, 2)

        layout.addLayout(grid)
        layout.addStretch()
        return pagina

    def _crear_pagina_mapa(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(TituloSeccion(
            "Mapa de Madrid",
            "Estaciones, líneas y planificador de viaje"
        ))

        mapa_card = TarjetaLovely()
        mapa_layout = QVBoxLayout(mapa_card)
        mapa_layout.setContentsMargins(12, 12, 12, 12)
        mapa_layout.setSpacing(0)
        fila_zoom = QHBoxLayout()
        fila_zoom.setSpacing(8)
        btn_zoom_in = QPushButton("+")
        btn_zoom_out = QPushButton("-")
        btn_ajustar = QPushButton("Ajustar")
        btn_zoom_in.setObjectName("boton_claro")
        btn_zoom_out.setObjectName("boton_claro")
        btn_ajustar.setObjectName("boton_claro")
        btn_zoom_in.clicked.connect(self._accion_zoom_in)
        btn_zoom_out.clicked.connect(self._accion_zoom_out)
        btn_ajustar.clicked.connect(self._accion_ajustar_mapa)
        fila_zoom.addWidget(btn_zoom_in)
        fila_zoom.addWidget(btn_zoom_out)
        fila_zoom.addWidget(btn_ajustar)
        fila_zoom.addStretch()
        ayuda = QLabel("Rueda = zoom · Arrastrar = mover · Click estación = Google Maps")
        ayuda.setObjectName("texto_secundario")
        fila_zoom.addWidget(ayuda)
        fila_zoom.setEnabled(False)
        self._mapa = MapaEsquematico()
        mapa_layout.addWidget(PanelMapaLovely(self._mapa))
        layout.addWidget(mapa_card)

        grid = QGridLayout()
        grid.setSpacing(18)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)
        grid.addWidget(self._crear_panel_como_llegar(), 0, 0)
        grid.addWidget(self._crear_panel_detalle_ruta(), 0, 1)
        grid.addWidget(self._crear_panel_leyenda_lineas(), 0, 2)
        layout.addLayout(grid)
        return pagina

    def _crear_panel_como_llegar(self) -> QFrame:
        card = TarjetaLovely()
        card.setMinimumWidth(300)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(14)
        titulo = QLabel("⌁  Cómo llegar")
        titulo.setStyleSheet("font-size: 20px; font-weight: 900;")
        layout.addWidget(titulo)

        tabs = QHBoxLayout()
        tabs.setSpacing(4)
        self._btn_modo_estaciones = QPushButton("Por estaciones")
        self._btn_modo_direcciones = QPushButton("Por dirección")
        self._btn_modo_estaciones.setCheckable(True)
        self._btn_modo_direcciones.setCheckable(True)
        self._btn_modo_estaciones.clicked.connect(self._accion_modo_estaciones)
        self._btn_modo_direcciones.clicked.connect(self._accion_modo_direcciones)
        tabs.addWidget(self._btn_modo_estaciones)
        tabs.addWidget(self._btn_modo_direcciones)
        layout.addLayout(tabs)

        self._stack_modo_ruta = QStackedWidget()
        self._stack_modo_ruta.addWidget(self._crear_formulario_ruta_estaciones())
        self._stack_modo_ruta.addWidget(self._crear_formulario_ruta_direcciones())
        layout.addWidget(self._stack_modo_ruta)

        boton = QPushButton("⌁  Calcular ruta")
        boton.setObjectName("boton_rojo")
        boton.setMinimumHeight(48)
        boton.clicked.connect(self._accion_calcular_ruta_mapa)
        layout.addWidget(boton)
        layout.addStretch()
        self._aplicar_modo_ruta(0)
        return card

    def _crear_formulario_ruta_estaciones(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self._crear_label_formulario("ORIGEN"))
        self._combo_mapa_origen = QComboBox()
        self._combo_mapa_origen.setMinimumHeight(42)
        layout.addWidget(self._combo_mapa_origen)
        layout.addSpacing(8)
        layout.addWidget(self._crear_label_formulario("DESTINO"))
        self._combo_mapa_destino = QComboBox()
        self._combo_mapa_destino.setMinimumHeight(42)
        layout.addWidget(self._combo_mapa_destino)
        return widget

    def _crear_formulario_ruta_direcciones(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)
        layout.addWidget(self._crear_label_formulario("CALLE DE ORIGEN"))
        self._input_dir_origen = QLineEdit()
        self._input_dir_origen.setPlaceholderText("Ej: Calle Gran Vía 1")
        self._input_dir_origen.setText("Puerta del Sol")
        layout.addWidget(self._input_dir_origen)
        layout.addSpacing(8)
        layout.addWidget(self._crear_label_formulario("CALLE DE DESTINO"))
        self._input_dir_destino = QLineEdit()
        self._input_dir_destino.setPlaceholderText("Ej: Paseo de la Castellana 95")
        self._input_dir_destino.setText("Estadio Santiago Bernabéu")
        layout.addWidget(self._input_dir_destino)
        texto = QLabel(
            "Usamos OpenStreetMap para localizar la dirección y elegimos "
            "la estación conocida más cercana."
        )
        texto.setWordWrap(True)
        texto.setObjectName("texto_secundario")
        layout.addWidget(texto)
        return widget

    def _crear_panel_detalle_ruta(self) -> QFrame:
        card = TarjetaLovely()
        card.setMinimumWidth(320)
        card.setStyleSheet(f"""
            QFrame#tarjeta_lovely {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-left: 4px solid {Colores.ROJO};
                border-radius: 12px;
            }}
        """)
        self._layout_detalle_ruta = QVBoxLayout(card)
        self._layout_detalle_ruta.setContentsMargins(26, 20, 26, 20)
        self._layout_detalle_ruta.setSpacing(12)
        return card

    def _crear_panel_leyenda_lineas(self) -> QFrame:
        card = TarjetaLovely()
        card.setMinimumWidth(260)
        self._layout_leyenda_lineas = QVBoxLayout(card)
        self._layout_leyenda_lineas.setContentsMargins(20, 20, 20, 20)
        self._layout_leyenda_lineas.setSpacing(12)
        return card

    def _crear_label_formulario(self, texto: str) -> QLabel:
        label = QLabel(texto)
        label.setStyleSheet(
            f"color: {Colores.TEXTO_SECUNDARIO}; "
            f"font-size: {Fuentes.TAMANO_PEQUENO}px; "
            "font-weight: 900; letter-spacing: 1px;"
        )
        return label

    def _crear_pagina_lineas(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(TituloSeccion(
            "Vista Líneas",
            "Estructura ordenada estación a estación"
        ))

        grid = QGridLayout()
        grid.setSpacing(24)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)

        izquierda = QWidget()
        izquierda_layout = QVBoxLayout(izquierda)
        izquierda_layout.setContentsMargins(0, 0, 0, 0)
        izquierda_layout.setSpacing(24)

        card_linea = TarjetaLovely()
        card_linea_layout = QVBoxLayout(card_linea)
        card_linea_layout.setContentsMargins(20, 20, 20, 20)
        card_linea_layout.setSpacing(16)
        selector = QHBoxLayout()
        selector.addWidget(QLabel("Línea:"))
        self._layout_botones_linea = QGridLayout()
        self._layout_botones_linea.setSpacing(8)
        selector.addLayout(self._layout_botones_linea, 1)
        self._lbl_estado_linea = QLabel("")
        selector.addWidget(self._lbl_estado_linea)
        card_linea_layout.addLayout(selector)
        self._layout_timeline_linea = QVBoxLayout()
        self._layout_timeline_linea.setSpacing(0)
        card_linea_layout.addLayout(self._layout_timeline_linea)
        izquierda_layout.addWidget(card_linea)

        tabla_card = TarjetaLovely()
        tabla_layout = QVBoxLayout(tabla_card)
        tabla_layout.setContentsMargins(20, 20, 20, 20)
        tabla_layout.setSpacing(14)
        tabla_layout.addWidget(TituloSeccion("Tabla de líneas"))
        self._tabla_lineas_resumen = TablaEstilizada([
            "Línea", "Estaciones", "Circular", "Estado"
        ])
        self._tabla_lineas_resumen.setMinimumHeight(260)
        tabla_layout.addWidget(self._tabla_lineas_resumen)
        izquierda_layout.addWidget(tabla_card)

        grid.addWidget(izquierda, 0, 0, 1, 2)

        metodos = TarjetaLovely()
        metodos_layout = QVBoxLayout(metodos)
        metodos_layout.setContentsMargins(20, 20, 20, 20)
        metodos_layout.setSpacing(12)
        metodos_layout.addWidget(TituloSeccion("Métodos de Lineas"))
        metodos_datos = [
            ("a_estaciones()", "Convierte a vista Estaciones preservando vecinos."),
            ("es_circular(linea)", "True si la última conecta con la primera."),
            ("__eq__(other)", "Igualdad lógica entre dos redes."),
            ("quitar_linea(id)", "Quita conexiones y conserva estaciones."),
        ]
        for nombre, descripcion in metodos_datos:
            metodos_layout.addWidget(self._crear_bloque_metodo(nombre, descripcion))
        metodos_layout.addStretch()
        grid.addWidget(metodos, 0, 2)

        layout.addLayout(grid)
        return pagina

    def _crear_pagina_estaciones(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(TituloSeccion(
            "Vista Estaciones",
            "Cada estación conoce sus líneas y vecinos por línea"
        ))

        grid = QGridLayout()
        grid.setSpacing(24)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)

        listado = TarjetaLovely()
        listado_layout = QVBoxLayout(listado)
        listado_layout.setContentsMargins(20, 20, 20, 20)
        listado_layout.setSpacing(14)
        self._input_buscar_estacion = QLineEdit()
        self._input_buscar_estacion.setPlaceholderText("Buscar estación…")
        self._input_buscar_estacion.textChanged.connect(self._accion_filtrar_estaciones)
        listado_layout.addWidget(self._input_buscar_estacion)
        self._tabla_estaciones_global = TablaEstilizada([
            "Estación", "Líneas", "Nº", "Transbordo"
        ])
        self._tabla_estaciones_global.setMinimumHeight(500)
        self._tabla_estaciones_global.cellClicked.connect(
            self._accion_seleccionar_estacion_tabla
        )
        listado_layout.addWidget(self._tabla_estaciones_global)
        grid.addWidget(listado, 0, 0, 1, 2)

        derecha = QWidget()
        derecha_layout = QVBoxLayout(derecha)
        derecha_layout.setContentsMargins(0, 0, 0, 0)
        derecha_layout.setSpacing(24)

        top_card = TarjetaLovely()
        top_card.setStyleSheet(f"""
            QFrame#tarjeta_lovely {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-left: 4px solid {Colores.ROJO};
                border-radius: 12px;
            }}
        """)
        top_layout = QVBoxLayout(top_card)
        top_layout.setContentsMargins(20, 20, 20, 20)
        top_layout.addWidget(self._crear_label_formulario("★  ESTACIÓN CON MÁS LÍNEAS"))
        self._lbl_estacion_top_nombre = QLabel("-")
        self._lbl_estacion_top_nombre.setStyleSheet("font-size: 24px; font-weight: 900;")
        top_layout.addWidget(self._lbl_estacion_top_nombre)
        self._layout_estacion_top_lineas = QHBoxLayout()
        top_layout.addLayout(self._layout_estacion_top_lineas)
        self._lbl_estacion_top_detalle = QLabel("")
        self._lbl_estacion_top_detalle.setObjectName("texto_secundario")
        top_layout.addWidget(self._lbl_estacion_top_detalle)
        derecha_layout.addWidget(top_card)

        vecinos = TarjetaLovely()
        vecinos_layout = QVBoxLayout(vecinos)
        vecinos_layout.setContentsMargins(20, 20, 20, 20)
        vecinos_layout.setSpacing(12)
        vecinos_layout.addWidget(TituloSeccion(
            "Vecinos por línea",
            "Estructura para reconstrucción"
        ))
        self._combo_vecinos_estacion = QComboBox()
        self._combo_vecinos_estacion.currentTextChanged.connect(
            self._accion_cambiar_estacion_vecinos
        )
        vecinos_layout.addWidget(self._combo_vecinos_estacion)
        self._lbl_estacion_vecinos_nombre = QLabel("-")
        self._lbl_estacion_vecinos_nombre.setStyleSheet(
            "font-size: 22px; font-weight: 900;"
        )
        vecinos_layout.addWidget(self._lbl_estacion_vecinos_nombre)
        self._layout_lineas_estacion_seleccionada = QHBoxLayout()
        vecinos_layout.addLayout(self._layout_lineas_estacion_seleccionada)
        self._lbl_estacion_vecinos_detalle = QLabel("")
        self._lbl_estacion_vecinos_detalle.setObjectName("texto_secundario")
        self._lbl_estacion_vecinos_detalle.setWordWrap(True)
        vecinos_layout.addWidget(self._lbl_estacion_vecinos_detalle)
        self._layout_vecinos_estacion = QVBoxLayout()
        self._layout_vecinos_estacion.setSpacing(10)
        vecinos_layout.addLayout(self._layout_vecinos_estacion)
        vecinos_layout.addStretch()
        derecha_layout.addWidget(vecinos)
        derecha_layout.addStretch()

        grid.addWidget(derecha, 0, 2)
        layout.addLayout(grid)
        return pagina

    def _crear_pagina_consultas(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(TituloSeccion(
            "Consultas",
            "Operaciones lógicas sobre la red"
        ))

        grid = QGridLayout()
        grid.setSpacing(24)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)

        comparten = TarjetaLovely()
        comparten_layout = QVBoxLayout(comparten)
        comparten_layout.setContentsMargins(20, 20, 20, 20)
        comparten_layout.setSpacing(14)
        comparten_layout.addWidget(TituloSeccion("¿Comparten línea?"))
        fila = QHBoxLayout()
        self._combo_est_a = QComboBox()
        self._combo_est_b = QComboBox()
        fila.addWidget(self._combo_est_a)
        fila.addWidget(self._combo_est_b)
        comparten_layout.addLayout(fila)
        boton = QPushButton("Consultar")
        boton.clicked.connect(self._accion_consulta_comparten)
        comparten_layout.addWidget(boton)
        self._lbl_resultado_comparten = QLabel("")
        self._lbl_resultado_comparten.setWordWrap(True)
        self._lbl_resultado_comparten.setMinimumHeight(62)
        comparten_layout.addWidget(self._lbl_resultado_comparten)
        self._layout_lineas_comunes = QHBoxLayout()
        comparten_layout.addLayout(self._layout_lineas_comunes)
        grid.addWidget(comparten, 0, 0)

        top = TarjetaLovely()
        top_layout = QVBoxLayout(top)
        top_layout.setContentsMargins(20, 20, 20, 20)
        top_layout.setSpacing(14)
        top_layout.addWidget(TituloSeccion("Estación con más líneas"))
        self._lbl_consulta_top_nombre = QLabel("-")
        self._lbl_consulta_top_nombre.setStyleSheet("font-size: 26px; font-weight: 900;")
        top_layout.addWidget(self._lbl_consulta_top_nombre)
        self._lbl_consulta_top_detalle = QLabel("")
        self._lbl_consulta_top_detalle.setObjectName("texto_secundario")
        top_layout.addWidget(self._lbl_consulta_top_detalle)
        self._layout_consulta_top_lineas = QHBoxLayout()
        top_layout.addLayout(self._layout_consulta_top_lineas)
        top_layout.addStretch()
        grid.addWidget(top, 0, 1)

        longitud = TarjetaLovely()
        longitud_layout = QVBoxLayout(longitud)
        longitud_layout.setContentsMargins(20, 20, 20, 20)
        longitud_layout.setSpacing(14)
        longitud_layout.addWidget(TituloSeccion("Longitud de líneas"))
        self._layout_lineas_extremas = QGridLayout()
        self._layout_lineas_extremas.setSpacing(12)
        longitud_layout.addLayout(self._layout_lineas_extremas)
        grid.addWidget(longitud, 1, 0, 1, 2)

        circulares = TarjetaLovely()
        circulares_layout = QVBoxLayout(circulares)
        circulares_layout.setContentsMargins(20, 20, 20, 20)
        circulares_layout.setSpacing(14)
        circulares_layout.addWidget(TituloSeccion("Líneas circulares"))
        self._layout_circulares = QGridLayout()
        self._layout_circulares.setSpacing(12)
        circulares_layout.addLayout(self._layout_circulares)
        grid.addWidget(circulares, 2, 0, 1, 2)

        layout.addLayout(grid)
        layout.addStretch()
        return pagina

    def _crear_pagina_analisis(self) -> QWidget:
        pagina, layout = self._crear_scroll()
        layout.addWidget(TituloSeccion(
            "Análisis de Red",
            "Grafo, conectividad y criticidad"
        ))

        grid = QGridLayout()
        grid.setSpacing(24)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        grid.setColumnStretch(2, 1)

        grafo_card = TarjetaLovely()
        grafo_layout = QVBoxLayout(grafo_card)
        grafo_layout.setContentsMargins(20, 20, 20, 20)
        grafo_layout.setSpacing(14)
        grafo_layout.addWidget(TituloSeccion("Visualización del grafo"))
        self._grafo_red = GrafoRed()
        grafo_layout.addWidget(self._grafo_red)
        grid.addWidget(grafo_card, 0, 0, 1, 2)

        derecha = QWidget()
        derecha_layout = QVBoxLayout(derecha)
        derecha_layout.setContentsMargins(0, 0, 0, 0)
        derecha_layout.setSpacing(24)
        acciones = TarjetaLovely()
        acciones_layout = QVBoxLayout(acciones)
        acciones_layout.setContentsMargins(20, 20, 20, 20)
        acciones_layout.setSpacing(10)
        acciones_layout.addWidget(TituloSeccion("Acciones"))
        self._combo_linea_analisis = QComboBox()
        acciones_layout.addWidget(self._combo_linea_analisis)

        btn_conectividad = QPushButton("Comprobar conectividad")
        btn_conectividad.setObjectName("boton_claro")
        btn_conectividad.clicked.connect(self._accion_comprobar_conectividad)
        acciones_layout.addWidget(btn_conectividad)

        btn_quitar = QPushButton("Quitar línea…")
        btn_quitar.setObjectName("boton_claro")
        btn_quitar.clicked.connect(self._accion_simular_quitar_linea)
        acciones_layout.addWidget(btn_quitar)

        btn_criticidad = QPushButton("Calcular criticidad")
        btn_criticidad.setObjectName("boton_claro")
        btn_criticidad.clicked.connect(self._accion_calcular_criticidad)
        acciones_layout.addWidget(btn_criticidad)
        self._lbl_estado_red = QLabel("")
        self._lbl_estado_red.setWordWrap(True)
        acciones_layout.addWidget(self._lbl_estado_red)
        derecha_layout.addWidget(acciones)

        alerta = TarjetaLovely()
        alerta.setStyleSheet(f"""
            QFrame#tarjeta_lovely {{
                background-color: {Colores.SUPERFICIE};
                border: 1px solid {Colores.BORDE};
                border-left: 4px solid {Colores.ROJO};
                border-radius: 12px;
            }}
        """)
        alerta_layout = QVBoxLayout(alerta)
        alerta_layout.setContentsMargins(20, 18, 20, 18)
        self._lbl_alerta_critica = QLabel("")
        self._lbl_alerta_critica.setWordWrap(True)
        alerta_layout.addWidget(self._lbl_alerta_critica)
        derecha_layout.addWidget(alerta)
        derecha_layout.addStretch()
        grid.addWidget(derecha, 0, 2)
        layout.addLayout(grid)

        tabla_card = TarjetaLovely()
        tabla_layout = QVBoxLayout(tabla_card)
        tabla_layout.setContentsMargins(20, 20, 20, 20)
        tabla_layout.setSpacing(14)
        tabla_layout.addWidget(TituloSeccion(
            "Criticidad por línea",
            "Impacto de eliminar cada línea"
        ))
        self._tabla_criticidad = TablaEstilizada([
            "Línea", "Componentes tras eliminar", "Estaciones afectadas",
            "Índice", "Estado"
        ])
        self._tabla_criticidad.setMinimumHeight(320)
        tabla_layout.addWidget(self._tabla_criticidad)
        layout.addWidget(tabla_card)
        return pagina

    def _crear_bloque_metodo(self, nombre: str, descripcion: str) -> QFrame:
        bloque = QFrame()
        bloque.setStyleSheet(f"""
            QFrame {{
                background-color: {Colores.SUPERFICIE_SUAVE};
                border-radius: 10px;
            }}
        """)
        layout = QVBoxLayout(bloque)
        layout.setContentsMargins(12, 10, 12, 10)
        lbl_nombre = QLabel(nombre)
        lbl_nombre.setStyleSheet(
            f"color: {Colores.AZUL}; font-family: Consolas; "
            f"font-size: {Fuentes.TAMANO_PEQUENO}px; font-weight: 900;"
        )
        lbl_desc = QLabel(descripcion)
        lbl_desc.setWordWrap(True)
        lbl_desc.setObjectName("texto_secundario")
        layout.addWidget(lbl_nombre)
        layout.addWidget(lbl_desc)
        return bloque

    # ================================================================== #
    #  Carga y actualizacion
    # ================================================================== #

    def _cargar_excel_por_defecto(self):
        ruta = self._buscar_excel_por_defecto()
        if not ruta:
            self._actualizar_estado_archivo("", False)
            return

        mensaje = self._controlador.cargar_excel(ruta)
        if self._controlador.hay_datos_cargados():
            self._lbl_resultado_carga.setText(mensaje)
            self._barra_mensajes.mostrar_exito(mensaje)
            self._actualizar_estado_archivo(os.path.basename(ruta), True)
            self._actualizar_todo()
        else:
            self._barra_mensajes.mostrar_error(mensaje)

    def _buscar_excel_por_defecto(self) -> str:
        directorio_proyecto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        directorio_raiz = os.path.dirname(directorio_proyecto)
        directorio_data = os.path.join(directorio_raiz, "data")

        if not os.path.isdir(directorio_data):
            return ""

        archivos = os.listdir(directorio_data)
        archivos.sort()
        for archivo in archivos:
            extension = os.path.splitext(archivo)[1].lower()
            if extension in (".xlsx", ".xlsm", ".xltx"):
                return os.path.join(directorio_data, archivo)
        return ""

    def _accion_cargar_excel(self):
        ruta, tipo = QFileDialog.getOpenFileName(
            self,
            "Seleccionar archivo Excel del Metro",
            "",
            "Archivos Excel (*.xlsx *.xlsm *.xltx);;Todos (*.*)"
        )
        if not ruta:
            return

        mensaje = self._controlador.cargar_excel(ruta)
        if self._controlador.hay_datos_cargados():
            nombre = os.path.basename(ruta)
            self._lbl_resultado_carga.setText(mensaje)
            self._barra_mensajes.mostrar_exito(mensaje)
            self._actualizar_estado_archivo(nombre, True)
            self._actualizar_todo()
        else:
            self._actualizar_estado_archivo("", False)
            self._barra_mensajes.mostrar_error(mensaje)

    def _actualizar_estado_archivo(self, nombre_archivo: str, validado: bool):
        self._barra_superior.actualizar_archivo(nombre_archivo, validado)
        if nombre_archivo:
            self._lbl_archivo_carga.setText(
                "Resultado: archivo validado. RedMetro creada desde " + nombre_archivo + "."
            )
        else:
            self._lbl_archivo_carga.setText("Sin archivo validado")

    def _actualizar_todo(self):
        self._actualizar_inicio()
        self._actualizar_combos()
        self._actualizar_tabla_dashboard()
        self._actualizar_selector_lineas()
        self._actualizar_vista_linea_actual()
        self._actualizar_tabla_lineas_resumen()
        self._actualizar_tabla_estaciones_global()
        self._actualizar_panes_estaciones()
        self._actualizar_pagina_consultas()
        self._actualizar_ruta_mapa_inicial()
        self._actualizar_leyenda_lineas()
        self._actualizar_mapa()
        self._actualizar_analisis()

    def _actualizar_inicio(self):
        resumen = self._controlador.obtener_resumen()
        if not resumen:
            return

        self._tarjeta_lineas.actualizar(str(resumen["num_lineas"]), "Activas")
        self._tarjeta_estaciones.actualizar(
            str(resumen["num_estaciones"]), "Normalizadas"
        )
        self._tarjeta_compartidas.actualizar(
            str(resumen["num_estaciones_compartidas"]), "Transbordos"
        )
        if resumen["es_conexo"]:
            self._tarjeta_conexo.actualizar("OK", str(resumen["componentes"]) + " componente")
        else:
            self._tarjeta_conexo.actualizar(
                "NO", str(resumen["componentes"]) + " componentes"
            )

    def _actualizar_combos(self):
        estaciones = self._controlador.obtener_nombres_estaciones()
        lineas = self._controlador.obtener_nombres_lineas()
        combos_estaciones = [
            self._combo_mapa_origen,
            self._combo_mapa_destino,
            self._combo_est_a,
            self._combo_est_b,
            self._combo_vecinos_estacion,
        ]
        for combo in combos_estaciones:
            combo.blockSignals(True)
            combo.clear()
            for estacion in estaciones:
                combo.addItem(estacion)
            combo.blockSignals(False)

        self._seleccionar_si_existe(self._combo_mapa_origen, "Sol")
        self._seleccionar_destino_mapa()
        self._seleccionar_si_existe(self._combo_est_a, "Sol")
        self._seleccionar_si_existe(self._combo_est_b, "Tribunal")
        self._seleccionar_estacion_vecinos_inicial()

        self._combo_linea_analisis.blockSignals(True)
        self._combo_linea_analisis.clear()
        for linea in lineas:
            self._combo_linea_analisis.addItem(linea)
        self._combo_linea_analisis.blockSignals(False)

    def _actualizar_tabla_dashboard(self):
        filas = []
        datos = self._controlador.obtener_lineas_presentacion()
        for linea in datos:
            filas.append((
                linea["nombre"],
                str(linea["declarado"]),
                str(linea["cantidad"]),
                "Validado",
            ))
        self._tabla_dashboard.rellenar(filas)

    def _actualizar_selector_lineas(self):
        self._vaciar_layout(self._layout_botones_linea)
        self._botones_linea_vista = []
        lineas = self._controlador.obtener_lineas_presentacion()

        if not lineas:
            self._linea_vista_actual = ""
            return

        if not self._linea_vista_actual:
            self._linea_vista_actual = lineas[0]["nombre_original"]

        columnas = 2
        for indice in range(len(lineas)):
            linea = lineas[indice]
            texto = linea["id"] + "  " + linea["nombre"]
            boton = QPushButton(texto)
            boton.setCheckable(True)
            boton.setCursor(Qt.PointingHandCursor)
            boton.clicked.connect(self._crear_manejador_linea(linea["nombre_original"]))
            self._botones_linea_vista.append((linea["nombre_original"], boton))
            fila = indice // columnas
            columna = indice % columnas
            self._layout_botones_linea.addWidget(boton, fila, columna)
        self._marcar_boton_linea()

    def _actualizar_vista_linea_actual(self):
        if not self._linea_vista_actual:
            return

        estaciones = self._controlador.obtener_estaciones_de_linea(
            self._linea_vista_actual
        )
        lineas = self._controlador.obtener_lineas_presentacion()
        linea_actual = {}
        for linea in lineas:
            if linea["nombre_original"] == self._linea_vista_actual:
                linea_actual = linea
                break

        if not linea_actual:
            return

        detalle = str(linea_actual["cantidad"]) + " estaciones"
        if linea_actual["circular"]:
            detalle += " · Circular"
        else:
            detalle += " · No circular"
        self._lbl_estado_linea.setText(detalle)

        self._vaciar_layout(self._layout_timeline_linea)
        visibles = CatalogoLovelyMetro.estaciones_visibles(
            estaciones, linea_actual["circular"]
        )
        for indice in range(len(visibles)):
            self._layout_timeline_linea.addWidget(
                self._crear_fila_timeline(
                    indice + 1,
                    visibles[indice],
                    len(visibles),
                    linea_actual["color"],
                )
            )
        if linea_actual["circular"] and visibles:
            cierre = QLabel("↺ vuelve a " + visibles[0])
            cierre.setObjectName("texto_secundario")
            self._layout_timeline_linea.addWidget(cierre)

    def _actualizar_tabla_lineas_resumen(self):
        filas = []
        lineas = self._controlador.obtener_lineas_presentacion()
        for linea in lineas:
            circular = "Sí" if linea["circular"] else "No"
            filas.append((linea["nombre"], str(linea["cantidad"]), circular, "validado"))
        self._tabla_lineas_resumen.rellenar(filas)

    def _actualizar_tabla_estaciones_global(self):
        self._datos_estaciones_completos = self._controlador.obtener_datos_estaciones()
        self._tabla_estaciones_global.rellenar(self._datos_estaciones_completos)
        self._seleccionar_fila_estacion_visible(self._estacion_vecinos_actual)

    def _actualizar_panes_estaciones(self):
        top = self._controlador.obtener_estacion_top_presentacion()
        self._vaciar_layout(self._layout_estacion_top_lineas)
        if top:
            self._lbl_estacion_top_nombre.setText(top["nombre"])
            self._lbl_estacion_top_detalle.setText(
                str(top["cantidad"]) + " líneas convergen en este nodo."
            )
            for indice in range(len(top["ids"])):
                self._layout_estacion_top_lineas.addWidget(
                    LinePill(top["ids"][indice], top["colores"][indice])
                )
            self._layout_estacion_top_lineas.addStretch()

        self._actualizar_detalle_estacion_seleccionada()

    def _actualizar_pagina_consultas(self):
        top = self._controlador.obtener_estacion_top_presentacion()
        self._vaciar_layout(self._layout_consulta_top_lineas)
        if top:
            self._lbl_consulta_top_nombre.setText(top["nombre"])
            self._lbl_consulta_top_detalle.setText(
                str(top["cantidad"]) + " líneas convergentes"
            )
            for indice in range(len(top["ids"])):
                self._layout_consulta_top_lineas.addWidget(
                    LinePill(top["ids"][indice], top["colores"][indice])
                )
            self._layout_consulta_top_lineas.addStretch()

        self._vaciar_layout(self._layout_lineas_extremas)
        linea_larga = self._controlador.obtener_linea_mas_larga_presentacion()
        linea_corta = self._controlador.obtener_linea_mas_corta_presentacion()
        if linea_larga:
            self._layout_lineas_extremas.addWidget(
                self._crear_bloque_linea_extrema(linea_larga, "Línea más larga"),
                0,
                0,
            )
        if linea_corta:
            self._layout_lineas_extremas.addWidget(
                self._crear_bloque_linea_extrema(linea_corta, "Línea más corta"),
                0,
                1,
            )
        if not linea_larga and not linea_corta:
            self._layout_lineas_extremas.addWidget(QLabel("No hay líneas cargadas."), 0, 0)

        self._vaciar_layout(self._layout_circulares)
        circulares = self._controlador.obtener_lineas_circulares_presentacion()
        if not circulares:
            self._layout_circulares.addWidget(QLabel("No hay líneas circulares."), 0, 0)
        else:
            for indice in range(len(circulares)):
                self._layout_circulares.addWidget(
                    self._crear_bloque_circular(circulares[indice]),
                    indice // 3,
                    indice % 3,
                )

        self._accion_consulta_comparten()

    def _actualizar_ruta_mapa_inicial(self):
        origen = self._combo_mapa_origen.currentText().strip()
        destino = self._combo_mapa_destino.currentText().strip()
        if not origen or not destino:
            self._ruta_mapa_actual = {}
            self._actualizar_detalle_ruta({})
            return
        self._ruta_mapa_actual = self._controlador.obtener_ruta_mas_corta(origen, destino)
        self._actualizar_detalle_ruta(self._ruta_mapa_actual)

    def _actualizar_leyenda_lineas(self):
        self._vaciar_layout(self._layout_leyenda_lineas)
        titulo = self._crear_label_formulario("LÍNEAS")
        self._layout_leyenda_lineas.addWidget(titulo)

        grid = QGridLayout()
        grid.setSpacing(8)
        lineas = self._controlador.obtener_lineas_presentacion()
        for indice in range(len(lineas)):
            grid.addWidget(self._crear_fila_leyenda(lineas[indice]), indice // 2, indice % 2)
        self._layout_leyenda_lineas.addLayout(grid)

        separador = QFrame()
        separador.setFrameShape(QFrame.HLine)
        separador.setStyleSheet(f"color: {Colores.BORDE};")
        self._layout_leyenda_lineas.addWidget(separador)
        self._layout_leyenda_lineas.addWidget(QLabel("○  Estación"))
        self._layout_leyenda_lineas.addWidget(QLabel("◉  Transbordo"))
        self._layout_leyenda_lineas.addStretch()

    def _actualizar_mapa(self):
        datos = self._controlador.obtener_mapa_presentacion("Todas")
        compartidas = self._controlador.obtener_estaciones_compartidas()
        self._mapa.dibujar(datos, compartidas, self._ruta_mapa_actual)

    def _actualizar_analisis(self):
        resumen = self._controlador.obtener_resumen()
        if not resumen:
            return

        datos = self._controlador.obtener_mapa_presentacion("Todas")
        compartidas = self._controlador.obtener_estaciones_compartidas()
        self._grafo_red.dibujar(datos, compartidas)

        if resumen["es_conexo"]:
            self._lbl_estado_red.setText("✓ Red conexa · 1 componente")
            self._lbl_estado_red.setStyleSheet(
                f"background-color: {Colores.VERDE_FONDO}; color: {Colores.VERDE}; "
                "border-radius: 10px; padding: 10px; font-weight: 800;"
            )
        else:
            self._lbl_estado_red.setText(
                "Red no conexa · " + str(resumen["componentes"]) + " componentes"
            )
            self._lbl_estado_red.setStyleSheet(
                f"background-color: #fee2e2; color: {Colores.ROJO}; "
                "border-radius: 10px; padding: 10px; font-weight: 800;"
            )

        criticidades = self._controlador.obtener_criticidades()
        filas_criticidad = []
        for dato in criticidades:
            filas_criticidad.append((
                dato["linea"],
                str(dato["componentes"]),
                str(dato["afectadas"]),
                f"{dato['indice']:.2f}",
                dato["estado"],
            ))
        self._tabla_criticidad.rellenar(filas_criticidad)

        if criticidades:
            principal = criticidades[0]
            self._lbl_alerta_critica.setText(
                "Línea crítica detectada\n"
                "Eliminar " + principal["linea"] + " fragmenta la red en "
                + str(principal["componentes"]) + " componentes."
            )
        else:
            self._lbl_alerta_critica.setText("No hay criticidad calculada.")

    def _accion_comprobar_conectividad(self):
        resumen = self._controlador.obtener_resumen()
        if not resumen:
            self._lbl_estado_red.setText("No hay datos cargados.")
            return

        componentes = self._controlador.obtener_componentes()
        datos = self._controlador.obtener_mapa_presentacion("Todas")
        compartidas = self._controlador.obtener_estaciones_compartidas()
        self._grafo_red.dibujar(datos, compartidas)
        if resumen["es_conexo"]:
            texto = "Red conexa · 1 componente\n"
        else:
            texto = "Red no conexa · " + str(resumen["componentes"]) + " componentes\n"
        texto += self._formatear_componentes(componentes)
        self._lbl_estado_red.setText(texto)
        self._barra_mensajes.mostrar_info("Conectividad comprobada.")

    def _accion_simular_quitar_linea(self):
        linea = self._combo_linea_analisis.currentText().strip()
        if not linea:
            self._lbl_estado_red.setText("Selecciona una línea para simular.")
            return

        resultado = self._controlador.consultar_quitar_linea(linea)
        self._lbl_estado_red.setText(resultado)

        datos = self._datos_mapa_sin_linea(linea)
        compartidas = self._controlador.obtener_estaciones_compartidas()
        self._grafo_red.dibujar(datos, compartidas)

        self._lbl_alerta_critica.setText(
            "Simulación no destructiva\n"
            "La red original no se modifica. El grafo elimina las conexiones de "
            + linea + " y conserva sus estaciones."
        )
        self._barra_mensajes.mostrar_info("Simulación calculada sin modificar la red.")

    def _accion_calcular_criticidad(self):
        self._actualizar_analisis()
        self._barra_mensajes.mostrar_exito("Criticidad recalculada.")

    def _datos_mapa_sin_linea(self, linea_excluida: str) -> list:
        datos = []
        lineas = self._controlador.obtener_mapa_presentacion("Todas")
        estaciones_excluidas = []
        for linea in lineas:
            if linea["nombre_original"] != linea_excluida:
                datos.append(linea)
            else:
                estaciones_excluidas = list(linea["estaciones"])

        for estacion in estaciones_excluidas:
            datos.append({
                "nombre_original": "Nodo aislado",
                "id": "N",
                "nombre": "Nodo aislado",
                "color": Colores.TEXTO_MUTED,
                "estaciones": [estacion],
                "cantidad": 1,
                "circular": False,
                "estado": "aislado",
                "declarado": 1,
            })
        return datos

    def _formatear_componentes(self, componentes: list) -> str:
        if not componentes:
            return "Sin componentes calculadas."

        partes = []
        limite_componentes = 4
        for indice in range(len(componentes)):
            if indice >= limite_componentes:
                partes.append("... +" + str(len(componentes) - limite_componentes) + " componente(s)")
                break

            componente = componentes[indice]
            muestra = componente[:6]
            texto = ", ".join(muestra)
            if len(componente) > 6:
                texto += "... +" + str(len(componente) - 6)
            partes.append("Componente " + str(indice + 1) + ": " + texto)
        return "\n".join(partes)

    # ================================================================== #
    #  Acciones de vistas
    # ================================================================== #

    def _crear_manejador_linea(self, nombre_linea: str):
        def manejador():
            self._linea_vista_actual = nombre_linea
            self._marcar_boton_linea()
            self._actualizar_vista_linea_actual()
        return manejador

    def _marcar_boton_linea(self):
        for nombre, boton in self._botones_linea_vista:
            activo = nombre == self._linea_vista_actual
            boton.setChecked(activo)
            if activo:
                boton.setStyleSheet(f"""
                    QPushButton {{
                        background-color: #fde8ec;
                        color: {Colores.TEXTO_PRIMARIO};
                        border: 1px solid {Colores.ROJO};
                        border-radius: 8px;
                        text-align: left;
                    }}
                """)
            else:
                boton.setStyleSheet(f"""
                    QPushButton {{
                        background-color: {Colores.SUPERFICIE};
                        color: {Colores.TEXTO_PRIMARIO};
                        border: 1px solid {Colores.BORDE};
                        border-radius: 8px;
                        text-align: left;
                    }}
                    QPushButton:hover {{
                        background-color: {Colores.SUPERFICIE_SUAVE};
                    }}
                """)

    def _accion_filtrar_estaciones(self, texto: str):
        texto_lower = texto.lower().strip()
        if texto_lower == "":
            self._tabla_estaciones_global.rellenar(self._datos_estaciones_completos)
            self._seleccionar_fila_estacion_visible(self._estacion_vecinos_actual)
            return

        filtradas = []
        for fila in self._datos_estaciones_completos:
            nombre = fila[0].lower()
            lineas = fila[1].lower()
            if texto_lower in nombre or texto_lower in lineas:
                filtradas.append(fila)
        self._tabla_estaciones_global.rellenar(filtradas)
        self._seleccionar_fila_estacion_visible(self._estacion_vecinos_actual)

    def _accion_seleccionar_estacion_tabla(self, fila: int, columna: int):
        item = self._tabla_estaciones_global.item(fila, 0)
        if item is None:
            return
        self._establecer_estacion_vecinos(item.text(), True, False)

    def _accion_cambiar_estacion_vecinos(self, estacion: str):
        estacion_limpia = estacion.strip()
        if not estacion_limpia:
            return
        self._establecer_estacion_vecinos(estacion_limpia, False, True)

    def _seleccionar_estacion_vecinos_inicial(self):
        estaciones = self._controlador.obtener_nombres_estaciones()
        if not estaciones:
            self._estacion_vecinos_actual = ""
            return

        seleccion = ""
        if self._estacion_vecinos_actual in estaciones:
            seleccion = self._estacion_vecinos_actual
        elif "Sol" in estaciones:
            seleccion = "Sol"
        else:
            seleccion = estaciones[0]

        self._establecer_estacion_vecinos(seleccion, True, True)

    def _establecer_estacion_vecinos(
        self, estacion: str, sincronizar_combo: bool, sincronizar_tabla: bool
    ):
        if not estacion:
            return

        self._estacion_vecinos_actual = estacion

        if sincronizar_combo:
            self._combo_vecinos_estacion.blockSignals(True)
            indice = self._combo_vecinos_estacion.findText(estacion)
            if indice >= 0:
                self._combo_vecinos_estacion.setCurrentIndex(indice)
            self._combo_vecinos_estacion.blockSignals(False)

        if sincronizar_tabla:
            self._seleccionar_fila_estacion_visible(estacion)

        self._actualizar_detalle_estacion_seleccionada()

    def _actualizar_detalle_estacion_seleccionada(self):
        self._vaciar_layout(self._layout_lineas_estacion_seleccionada)
        self._vaciar_layout(self._layout_vecinos_estacion)

        estacion = self._estacion_vecinos_actual
        if not estacion:
            estacion = self._combo_vecinos_estacion.currentText().strip()
        if not estacion:
            self._lbl_estacion_vecinos_nombre.setText("-")
            self._lbl_estacion_vecinos_detalle.setText("Selecciona una estación.")
            return

        detalle = self._obtener_detalle_estacion(estacion)
        if not detalle:
            self._lbl_estacion_vecinos_nombre.setText(estacion)
            self._lbl_estacion_vecinos_detalle.setText(
                "No se ha encontrado información de líneas para esta estación."
            )
            return

        self._lbl_estacion_vecinos_nombre.setText(estacion)
        if detalle["transbordo"]:
            tipo_estacion = "Transbordo"
        else:
            tipo_estacion = "Estación de línea única"
        self._lbl_estacion_vecinos_detalle.setText(
            str(detalle["cantidad"]) + " línea(s) en esta estación · "
            + tipo_estacion + "."
        )

        for indice in range(len(detalle["ids"])):
            self._layout_lineas_estacion_seleccionada.addWidget(
                LinePill(detalle["ids"][indice], detalle["colores"][indice])
            )
        self._layout_lineas_estacion_seleccionada.addStretch()

        vecinos = self._controlador.obtener_vecinos_estacion(estacion)
        if not vecinos:
            aviso = QLabel("Esta estación no tiene vecinos en las líneas cargadas.")
            aviso.setObjectName("texto_secundario")
            aviso.setWordWrap(True)
            self._layout_vecinos_estacion.addWidget(aviso)
            return

        for vecino in vecinos:
            self._layout_vecinos_estacion.addWidget(self._crear_bloque_vecino(vecino))

    def _obtener_detalle_estacion(self, estacion: str) -> dict:
        estaciones = self._controlador.obtener_estaciones_presentacion()
        for detalle in estaciones:
            if detalle["nombre"] == estacion:
                return detalle
        return {}

    def _seleccionar_fila_estacion_visible(self, estacion: str):
        if not estacion:
            return

        self._tabla_estaciones_global.clearSelection()
        for fila in range(self._tabla_estaciones_global.rowCount()):
            item = self._tabla_estaciones_global.item(fila, 0)
            if item is not None and item.text() == estacion:
                self._tabla_estaciones_global.selectRow(fila)
                return

    def _accion_modo_estaciones(self):
        self._aplicar_modo_ruta(0)

    def _accion_modo_direcciones(self):
        self._aplicar_modo_ruta(1)

    def _aplicar_modo_ruta(self, indice: int):
        self._stack_modo_ruta.setCurrentIndex(indice)
        activo_estaciones = indice == 0
        self._btn_modo_estaciones.setChecked(activo_estaciones)
        self._btn_modo_direcciones.setChecked(not activo_estaciones)
        self._estilizar_boton_modo(self._btn_modo_estaciones, activo_estaciones)
        self._estilizar_boton_modo(self._btn_modo_direcciones, not activo_estaciones)

    def _estilizar_boton_modo(self, boton: QPushButton, activo: bool):
        if activo:
            boton.setStyleSheet(f"""
                QPushButton {{
                    background-color: {Colores.SUPERFICIE};
                    color: {Colores.TEXTO_PRIMARIO};
                    border: 1px solid {Colores.BORDE_SUAVE};
                    border-radius: 10px;
                    font-weight: 800;
                }}
            """)
        else:
            boton.setStyleSheet(f"""
                QPushButton {{
                    background-color: {Colores.SUPERFICIE_SUAVE};
                    color: {Colores.TEXTO_SECUNDARIO};
                    border: none;
                    border-radius: 10px;
                    font-weight: 700;
                }}
            """)

    def _accion_calcular_ruta_mapa(self):
        if self._stack_modo_ruta.currentIndex() == 0:
            origen = self._combo_mapa_origen.currentText().strip()
            destino = self._combo_mapa_destino.currentText().strip()
            self._ruta_mapa_actual = self._controlador.obtener_ruta_mas_corta(
                origen, destino
            )
        else:
            self._barra_mensajes.mostrar_info("Buscando direcciones en OpenStreetMap...")
            self._ruta_mapa_actual = self._controlador.obtener_ruta_por_direcciones(
                self._input_dir_origen.text(),
                self._input_dir_destino.text(),
            )

        self._actualizar_detalle_ruta(self._ruta_mapa_actual)
        self._actualizar_mapa()
        if self._ruta_mapa_actual.get("error"):
            self._barra_mensajes.mostrar_error(self._ruta_mapa_actual["error"])
        else:
            self._barra_mensajes.mostrar_exito("Ruta calculada correctamente.")

    def _accion_zoom_in(self):
        self._mapa.zoom_in()

    def _accion_zoom_out(self):
        self._mapa.zoom_out()

    def _accion_ajustar_mapa(self):
        self._mapa.ajustar()

    def _accion_consulta_comparten(self):
        est_a = self._combo_est_a.currentText().strip()
        est_b = self._combo_est_b.currentText().strip()
        self._vaciar_layout(self._layout_lineas_comunes)
        if not est_a or not est_b:
            self._lbl_resultado_comparten.setText("Selecciona dos estaciones.")
            return

        lineas_a = self._controlador.obtener_lineas_de_estacion(est_a)
        lineas_b = self._controlador.obtener_lineas_de_estacion(est_b)
        comunes = []
        for linea in lineas_a:
            if linea in lineas_b:
                comunes.append(linea)
        comunes.sort(key=CatalogoLovelyMetro.orden_linea)

        if comunes:
            self._lbl_resultado_comparten.setText(
                "Comparten " + str(len(comunes)) + " línea(s)"
            )
            self._lbl_resultado_comparten.setStyleSheet(
                f"background-color: {Colores.VERDE_FONDO}; color: {Colores.VERDE}; "
                "border-radius: 10px; padding: 12px; font-weight: 900;"
            )
            for linea in comunes:
                self._layout_lineas_comunes.addWidget(LinePill(
                    CatalogoLovelyMetro.id_linea(linea),
                    CatalogoLovelyMetro.color_linea(linea),
                ))
            self._layout_lineas_comunes.addStretch()
        else:
            self._lbl_resultado_comparten.setText("No comparten ninguna línea")
            self._lbl_resultado_comparten.setStyleSheet(
                f"background-color: #fee2e2; color: {Colores.ROJO}; "
                "border-radius: 10px; padding: 12px; font-weight: 900;"
            )

    def _accion_cambiar_tema(self):
        self._oscuro = not self._oscuro
        self._barra_superior.actualizar_tema(self._oscuro)
        if self._oscuro:
            self._barra_mensajes.mostrar_info("Tema oscuro activado en controles principales.")
        else:
            self._barra_mensajes.mostrar_info("Tema claro activado.")

    # ================================================================== #
    #  Constructores auxiliares
    # ================================================================== #

    def _crear_fila_timeline(
        self, numero: int, estacion: str, total: int, color: str
    ) -> QFrame:
        fila = QFrame()
        layout = QHBoxLayout(fila)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        marcador = QLabel(str(numero))
        marcador.setAlignment(Qt.AlignCenter)
        marcador.setFixedSize(32, 32)
        marcador.setStyleSheet(f"""
            background-color: {color};
            color: white;
            border-radius: 16px;
            font-size: 12px;
            font-weight: 900;
        """)
        layout.addWidget(marcador)

        textos = QVBoxLayout()
        nombre = QLabel(estacion)
        nombre.setStyleSheet("font-weight: 800;")
        detalle = QLabel("Posición " + str(numero) + " / " + str(total))
        detalle.setObjectName("texto_secundario")
        textos.addWidget(nombre)
        textos.addWidget(detalle)
        layout.addLayout(textos, 1)
        return fila

    def _crear_bloque_vecino(self, vecino: dict) -> QFrame:
        bloque = QFrame()
        bloque.setStyleSheet(f"""
            QFrame {{
                background-color: {Colores.SUPERFICIE_SUAVE};
                border-radius: 10px;
            }}
        """)
        layout = QVBoxLayout(bloque)
        layout.setContentsMargins(12, 10, 12, 10)
        fila = QHBoxLayout()
        fila.addWidget(LinePill(vecino["id"], vecino["color"]))
        nombre = QLabel(vecino["estacion"])
        nombre.setStyleSheet("font-weight: 800;")
        fila.addWidget(nombre)
        fila.addStretch()
        layout.addLayout(fila)
        anterior = vecino["anterior"] if vecino["anterior"] else "—"
        siguiente = vecino["siguiente"] if vecino["siguiente"] else "—"
        texto = QLabel("← " + anterior + " · → " + siguiente)
        texto.setObjectName("texto_secundario")
        layout.addWidget(texto)
        return bloque

    def _crear_bloque_circular(self, linea: dict) -> QFrame:
        bloque = QFrame()
        bloque.setStyleSheet(f"""
            QFrame {{
                background-color: {Colores.SUPERFICIE_SUAVE};
                border-radius: 10px;
            }}
        """)
        layout = QHBoxLayout(bloque)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)
        layout.addWidget(QLabel("↻"))
        layout.addWidget(LinePill(linea["id"], linea["color"]))
        texto = QVBoxLayout()
        nombre = QLabel(linea["nombre"])
        nombre.setStyleSheet("font-weight: 800;")
        detalle = QLabel(str(linea["cantidad"]) + " estaciones · cierra el ciclo")
        detalle.setObjectName("texto_secundario")
        texto.addWidget(nombre)
        texto.addWidget(detalle)
        layout.addLayout(texto, 1)
        layout.addWidget(StatusBadge("Circular", "info"))
        return bloque

    def _crear_bloque_linea_extrema(self, linea: dict, titulo: str) -> QFrame:
        bloque = QFrame()
        bloque.setStyleSheet(f"""
            QFrame {{
                background-color: {Colores.SUPERFICIE_SUAVE};
                border-radius: 10px;
            }}
        """)
        layout = QVBoxLayout(bloque)
        layout.setContentsMargins(14, 12, 14, 12)
        layout.setSpacing(10)

        etiqueta = QLabel(titulo.upper())
        etiqueta.setStyleSheet(
            f"color: {Colores.TEXTO_SECUNDARIO}; "
            f"font-size: {Fuentes.TAMANO_PEQUENO}px; "
            "font-weight: 900; letter-spacing: 1px;"
        )
        layout.addWidget(etiqueta)

        fila = QHBoxLayout()
        fila.setSpacing(10)
        fila.addWidget(LinePill(linea["id"], linea["color"]))
        nombre = QLabel(linea["nombre"])
        nombre.setWordWrap(True)
        nombre.setStyleSheet("font-weight: 800;")
        fila.addWidget(nombre, 1)
        layout.addLayout(fila)

        detalle = QLabel(str(linea["cantidad"]) + " estaciones")
        detalle.setObjectName("texto_secundario")
        layout.addWidget(detalle)
        return bloque

    def _crear_fila_leyenda(self, linea: dict) -> QWidget:
        fila = QWidget()
        layout = QHBoxLayout(fila)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(LinePill(linea["id"], linea["color"]))
        texto = QLabel(str(linea["cantidad"]) + " est.")
        texto.setObjectName("texto_secundario")
        layout.addWidget(texto)
        layout.addStretch()
        return fila

    def _actualizar_detalle_ruta(self, ruta: dict):
        self._vaciar_layout(self._layout_detalle_ruta)
        if not ruta:
            vacio = QLabel("Calcula una ruta para ver el detalle.")
            vacio.setObjectName("texto_secundario")
            self._layout_detalle_ruta.addWidget(vacio)
            self._layout_detalle_ruta.addStretch()
            return

        if ruta.get("error"):
            error = QLabel(ruta["error"])
            error.setWordWrap(True)
            error.setStyleSheet(
                f"background-color: #fee2e2; color: {Colores.ROJO}; "
                "border-radius: 10px; padding: 12px; font-weight: 800;"
            )
            self._layout_detalle_ruta.addWidget(error)
            self._layout_detalle_ruta.addStretch()
            return

        meta = ruta.get("meta", {})
        if meta:
            texto_meta = QLabel(
                "Origen → " + meta["origen_estacion"] + " ("
                + f"{meta['origen_km']:.2f}" + " km)\n"
                + "Destino → " + meta["destino_estacion"] + " ("
                + f"{meta['destino_km']:.2f}" + " km)"
            )
            texto_meta.setObjectName("texto_secundario")
            texto_meta.setWordWrap(True)
            self._layout_detalle_ruta.addWidget(texto_meta)

        self._layout_detalle_ruta.addLayout(self._crear_kpis_ruta(ruta))

        pasos = ruta.get("pasos", [])
        for indice in range(len(pasos)):
            self._layout_detalle_ruta.addWidget(self._crear_bloque_paso_ruta(pasos[indice]))
            if indice < len(pasos) - 1:
                transbordo = QLabel("↻  Transbordo en " + pasos[indice]["destino"])
                transbordo.setStyleSheet(
                    f"color: {Colores.AMBAR}; font-weight: 900; "
                    f"font-size: {Fuentes.TAMANO_PEQUENO}px;"
                )
                self._layout_detalle_ruta.addWidget(transbordo)

        separador = QFrame()
        separador.setFrameShape(QFrame.HLine)
        self._layout_detalle_ruta.addWidget(separador)
        footer = QLabel("◷  2 min/parada + 4 min/transbordo")
        footer.setObjectName("texto_secundario")
        self._layout_detalle_ruta.addWidget(footer)
        self._layout_detalle_ruta.addStretch()

    def _crear_kpis_ruta(self, ruta: dict) -> QGridLayout:
        grid = QGridLayout()
        datos = [
            ("PARADAS", str(ruta.get("paradas", 0))),
            ("TRANSBORDOS", str(ruta.get("transbordos", 0))),
            ("TIEMPO APROX", str(ruta.get("tiempo_estimado", 0)) + "'"),
        ]
        for indice in range(len(datos)):
            titulo, valor = datos[indice]
            caja = QVBoxLayout()
            lbl_titulo = QLabel(titulo)
            lbl_titulo.setAlignment(Qt.AlignCenter)
            lbl_titulo.setStyleSheet(
                f"color: {Colores.TEXTO_SECUNDARIO}; "
                f"font-size: {Fuentes.TAMANO_PEQUENO}px;"
            )
            lbl_valor = QLabel(valor)
            lbl_valor.setAlignment(Qt.AlignCenter)
            lbl_valor.setStyleSheet("font-size: 28px; font-weight: 900;")
            caja.addWidget(lbl_titulo)
            caja.addWidget(lbl_valor)
            grid.addLayout(caja, 0, indice)
        return grid

    def _crear_bloque_paso_ruta(self, paso: dict) -> QFrame:
        bloque = QFrame()
        layout = QVBoxLayout(bloque)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(6)
        fila = QHBoxLayout()
        fila.addWidget(LinePill(paso["id"], paso["color"]))
        fila.addWidget(QLabel(str(paso["paradas"]) + " paradas"))
        fila.addStretch()
        layout.addLayout(fila)

        tramo = QFrame()
        tramo.setStyleSheet(
            "QFrame { border-left: 3px solid " + paso["color"] + "; }"
        )
        tramo_layout = QVBoxLayout(tramo)
        tramo_layout.setContentsMargins(14, 4, 0, 4)
        origen = QLabel(paso["origen"] + " ↗")
        origen.setStyleSheet("font-weight: 900;")
        tramo_layout.addWidget(origen)
        intermedias = paso["estaciones"][1:-1]
        if intermedias:
            texto_intermedias = "→  " + " · ".join(intermedias)
        else:
            texto_intermedias = "→  directo"
        lbl_intermedias = QLabel(texto_intermedias)
        lbl_intermedias.setObjectName("texto_secundario")
        lbl_intermedias.setWordWrap(True)
        tramo_layout.addWidget(lbl_intermedias)
        destino = QLabel(paso["destino"] + " ↗")
        destino.setStyleSheet("font-weight: 900;")
        tramo_layout.addWidget(destino)
        layout.addWidget(tramo)
        return bloque

    def _seleccionar_si_existe(self, combo: QComboBox, texto: str):
        indice = combo.findText(texto)
        if indice >= 0:
            combo.setCurrentIndex(indice)

    def _seleccionar_destino_mapa(self):
        candidatos = ["Aeropuerto T1-T2-T3", "Aeropuerto T4", "Tribunal"]
        for candidato in candidatos:
            indice = self._combo_mapa_destino.findText(candidato)
            if indice >= 0:
                self._combo_mapa_destino.setCurrentIndex(indice)
                return
        if self._combo_mapa_destino.count() > 0:
            self._combo_mapa_destino.setCurrentIndex(self._combo_mapa_destino.count() - 1)

    def _vaciar_layout(self, layout):
        while layout.count() > 0:
            item = layout.takeAt(0)
            widget = item.widget()
            if widget is not None:
                widget.deleteLater()
            sublayout = item.layout()
            if sublayout is not None:
                self._vaciar_layout(sublayout)
