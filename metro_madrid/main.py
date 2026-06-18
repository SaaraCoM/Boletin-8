# ============================================================================
# main.py — Punto de entrada de la aplicación Metro Madrid
# ============================================================================

import sys
import os

# Añadir el directorio del proyecto al path para que los imports funcionen
directorio_proyecto = os.path.dirname(os.path.abspath(__file__))
if directorio_proyecto not in sys.path:
    sys.path.insert(0, directorio_proyecto)

from PySide6.QtWidgets import QApplication
from PySide6.QtGui import QFont

from interfaz.ventana_principal import VentanaPrincipal


def main():
    """Punto de entrada principal de la aplicación."""
    aplicacion = QApplication(sys.argv)

    # Fuente por defecto
    fuente = QFont("Segoe UI", 10)
    aplicacion.setFont(fuente)

    ventana = VentanaPrincipal()
    ventana.show()

    sys.exit(aplicacion.exec())



if __name__ == "__main__":
    main()
