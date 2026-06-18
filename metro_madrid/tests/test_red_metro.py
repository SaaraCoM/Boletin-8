# ============================================================================
# test_red_metro.py — Pruebas unitarias del dominio Metro de Madrid
# ============================================================================

import unittest
import sys
import os

# Añadir el directorio del proyecto al path
directorio_proyecto = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if directorio_proyecto not in sys.path:
    sys.path.insert(0, directorio_proyecto)

from dominio.lineas import Lineas
from dominio.estaciones import Estaciones
from dominio.linea import Linea
from dominio.estacion import Estacion
from dominio.red_metro import RedMetro
from aplicacion.controlador import Controlador
from dominio.excepciones import (
    LineaNoExistenteError,
    EstacionNoExistenteError,
    InformacionInsuficienteError,
)


class TestEntidadesBoletin9(unittest.TestCase):
    """Pruebas de Linea y Estacion como entidades hashables."""

    def test_linea_igualdad_hash_por_nombre(self):
        linea_a = Linea("L1", False)
        linea_b = Linea("L1", True)
        self.assertEqual(linea_a, linea_b)
        self.assertEqual(hash(linea_a), hash(linea_b))

    def test_estacion_igualdad_hash_por_nombre(self):
        estacion_a = Estacion("Sol", 40.417, -3.703)
        estacion_b = Estacion("Sol", 0.0, 0.0)
        self.assertEqual(estacion_a, estacion_b)
        self.assertEqual(hash(estacion_a), hash(estacion_b))

    def test_distancia_km_con_coordenadas(self):
        origen = Estacion("A", 0.0, 0.0)
        destino = Estacion("B", 0.0, 1.0)
        distancia = origen.distancia_km(destino)
        self.assertGreater(distancia, 111.0)
        self.assertLess(distancia, 112.0)

    def test_distancia_km_sin_coordenadas_lanza_error(self):
        origen = Estacion("A")
        destino = Estacion("B", 0.0, 1.0)
        with self.assertRaises(InformacionInsuficienteError):
            origen.distancia_km(destino)


class TestGrafoBoletin9(unittest.TestCase):
    """Pruebas del modelo exigido por el Boletin 9."""

    def setUp(self):
        self.linea_1 = Linea("L1")
        self.linea_2 = Linea("L2")
        self.a = Estacion("A", 0.0, 0.0)
        self.b = Estacion("B", 0.0, 1.0)
        self.c = Estacion("C", 0.0, 2.0)
        self.d = Estacion("D", 1.0, 2.0)
        self.lineas = Lineas({
            self.linea_1: [self.a, self.b, self.c],
            self.linea_2: [self.b, self.d],
        })

    def test_lineas_usa_grafo_con_objetos(self):
        grafo = self.lineas.grafo_lineas
        claves = list(grafo.keys())
        self.assertIsInstance(claves[0], Linea)
        self.assertIsInstance(grafo[claves[0]][0], Estacion)

    def test_to_estaciones_crea_orden_por_linea(self):
        estaciones = self.lineas.to_estaciones()
        grafo = estaciones.grafo_estaciones
        estacion_b = Estacion("B")
        self.assertEqual(grafo[estacion_b][self.linea_1], 1)
        self.assertEqual(grafo[estacion_b][self.linea_2], 0)

    def test_conversion_ida_y_vuelta_conserva_informacion(self):
        reconstruidas = self.lineas.to_estaciones().to_lineas()
        self.assertEqual(self.lineas, reconstruidas)

    def test_lineas_con_mas_paradas(self):
        self.assertEqual(self.lineas.lineas_con_mas_paradas(), ["L1"])

    def test_longitud_total_linea(self):
        longitud = self.lineas.longitud_total_linea("L1")
        self.assertGreater(longitud, 222.0)
        self.assertLess(longitud, 224.0)

    def test_linea_mas_larga_por_longitud(self):
        self.assertEqual(self.lineas.linea_mas_larga_por_longitud(), "L1")

    def test_transbordo_unico(self):
        estaciones = self.lineas.to_estaciones()
        self.assertTrue(estaciones.conectadas_con_un_transbordo("A", "D"))
        self.assertFalse(estaciones.conectadas_con_un_transbordo("A", "C"))


class TestLineas(unittest.TestCase):
    """Pruebas de la clase Lineas."""

    def setUp(self):
        """Datos de prueba con una red pequeña."""
        self.datos = {
            "Linea 1": ["A", "B", "C", "D"],
            "Linea 2": ["C", "E", "F"],
            "Linea 3": ["X", "Y", "Z", "X"],  # Circular
        }
        self.lineas = Lineas(self.datos)

    def test_nombres_lineas(self):
        nombres = self.lineas.nombres_lineas()
        self.assertEqual(len(nombres), 3)
        self.assertIn("Linea 1", nombres)
        self.assertIn("Linea 2", nombres)
        self.assertIn("Linea 3", nombres)

    def test_obtener_estaciones(self):
        estaciones = self.lineas.obtener_estaciones("Linea 1")
        self.assertEqual(estaciones, ["A", "B", "C", "D"])

    def test_obtener_estaciones_linea_inexistente(self):
        with self.assertRaises(LineaNoExistenteError):
            self.lineas.obtener_estaciones("Linea 99")

    def test_es_circular_true(self):
        self.assertTrue(self.lineas.es_circular("Linea 3"))

    def test_es_circular_false(self):
        self.assertFalse(self.lineas.es_circular("Linea 1"))

    def test_numero_lineas(self):
        self.assertEqual(self.lineas.numero_lineas(), 3)

    def test_numero_estaciones_de_linea_normal(self):
        self.assertEqual(self.lineas.numero_estaciones_de_linea("Linea 1"), 4)

    def test_numero_estaciones_de_linea_circular(self):
        self.assertEqual(self.lineas.numero_estaciones_de_linea("Linea 3"), 3)

    def test_linea_mas_larga(self):
        self.assertEqual(self.lineas.linea_mas_larga(), "Linea 1")

    def test_linea_mas_corta(self):
        self.assertEqual(self.lineas.linea_mas_corta(), "Linea 2")


class TestIgualdadLineas(unittest.TestCase):
    """Pruebas de igualdad lógica de Lineas."""

    def test_igualdad_mismos_datos(self):
        datos = {"L1": ["A", "B"], "L2": ["C", "D"]}
        lineas_a = Lineas(datos)
        lineas_b = Lineas(datos)
        self.assertEqual(lineas_a, lineas_b)

    def test_desigualdad_datos_distintos(self):
        lineas_a = Lineas({"L1": ["A", "B"]})
        lineas_b = Lineas({"L1": ["A", "C"]})
        self.assertNotEqual(lineas_a, lineas_b)

    def test_desigualdad_con_otro_tipo(self):
        lineas = Lineas({"L1": ["A"]})
        self.assertNotEqual(lineas, "no soy Lineas")


class TestConversionLineasAEstaciones(unittest.TestCase):
    """Pruebas de conversión Lineas -> Estaciones."""

    def setUp(self):
        self.datos = {
            "Linea 1": ["A", "B", "C"],
            "Linea 2": ["B", "D", "E"],
        }
        self.lineas = Lineas(self.datos)
        self.estaciones = self.lineas.a_estaciones()

    def test_estaciones_contiene_todas(self):
        nombres = self.estaciones.nombres_estaciones()
        self.assertEqual(len(nombres), 5)
        for est in ["A", "B", "C", "D", "E"]:
            self.assertIn(est, nombres)

    def test_estacion_compartida(self):
        lineas_b = self.estaciones.lineas_de_estacion("B")
        self.assertEqual(lineas_b, {"Linea 1", "Linea 2"})

    def test_estacion_unica(self):
        lineas_a = self.estaciones.lineas_de_estacion("A")
        self.assertEqual(lineas_a, {"Linea 1"})


class TestEstaciones(unittest.TestCase):
    """Pruebas de la clase Estaciones."""

    def setUp(self):
        self.datos = {
            "Linea 1": ["A", "B", "C"],
            "Linea 2": ["B", "D", "E"],
            "Linea 3": ["C", "D", "F"],
        }
        self.lineas = Lineas(self.datos)
        self.estaciones = self.lineas.a_estaciones()

    def test_comparten_linea_true(self):
        self.assertTrue(self.estaciones.comparten_linea("A", "B"))

    def test_comparten_linea_false(self):
        self.assertFalse(self.estaciones.comparten_linea("A", "D"))

    def test_estaciones_con_mas_lineas(self):
        top = self.estaciones.estaciones_con_mas_lineas()
        # B (L1, L2), C (L1, L3), D (L2, L3) tienen 2 líneas cada una
        self.assertEqual(len(top), 3)
        for est in ["B", "C", "D"]:
            self.assertIn(est, top)

    def test_lineas_de_estacion_inexistente(self):
        with self.assertRaises(EstacionNoExistenteError):
            self.estaciones.lineas_de_estacion("Z")


class TestIgualdadEstaciones(unittest.TestCase):
    """Pruebas de igualdad lógica de Estaciones."""

    def test_igualdad_mismos_datos(self):
        datos = {
            "L1": ["A", "B", "C"],
            "L2": ["B", "D"],
        }
        est_a = Lineas(datos).a_estaciones()
        est_b = Lineas(datos).a_estaciones()
        self.assertEqual(est_a, est_b)

    def test_desigualdad(self):
        est_a = Lineas({"L1": ["A", "B"]}).a_estaciones()
        est_b = Lineas({"L1": ["A", "C"]}).a_estaciones()
        self.assertNotEqual(est_a, est_b)


class TestReconstruccionEstacionesALineas(unittest.TestCase):
    """Pruebas de reconstrucción Estaciones -> Lineas."""

    def test_reconstruccion_lineas_normales(self):
        datos_orig = {
            "Linea 1": ["A", "B", "C", "D"],
            "Linea 2": ["E", "F", "G"],
        }
        lineas_orig = Lineas(datos_orig)
        estaciones = lineas_orig.a_estaciones()
        lineas_reconstruidas = estaciones.a_lineas()
        self.assertEqual(lineas_orig, lineas_reconstruidas)

    def test_reconstruccion_linea_circular(self):
        datos_orig = {
            "Linea C": ["X", "Y", "Z", "X"],
        }
        lineas_orig = Lineas(datos_orig)
        estaciones = lineas_orig.a_estaciones()
        lineas_reconstruidas = estaciones.a_lineas()
        self.assertEqual(lineas_orig, lineas_reconstruidas)

    def test_reconstruccion_sin_vecinos_lanza_error(self):
        # Estaciones creadas sin datos de vecinos
        est = Estaciones({"A": {"L1"}, "B": {"L1"}})
        with self.assertRaises(InformacionInsuficienteError):
            est.a_lineas()


class TestRedMetro(unittest.TestCase):
    """Pruebas de la clase RedMetro."""

    def setUp(self):
        self.datos = {
            "Linea 1": ["A", "B", "C"],
            "Linea 2": ["C", "D", "E"],
            "Linea 3": ["F", "G"],
        }
        self.red = RedMetro(Lineas(self.datos))

    def test_es_conexo_false(self):
        # L1-L2 conectadas (comparten C), L3 aislada
        self.assertFalse(self.red.es_conexo())

    def test_es_conexo_true(self):
        datos_conexos = {
            "L1": ["A", "B", "C"],
            "L2": ["C", "D", "E"],
        }
        red_conexa = RedMetro(Lineas(datos_conexos))
        self.assertTrue(red_conexa.es_conexo())

    def test_comparten_linea(self):
        self.assertTrue(self.red.comparten_linea("A", "C"))
        self.assertFalse(self.red.comparten_linea("A", "F"))

    def test_estaciones_con_mas_lineas(self):
        top = self.red.estaciones_con_mas_lineas()
        # C pertenece a L1 y L2
        self.assertIn("C", top)

    def test_es_circular(self):
        datos_circ = {
            "L1": ["A", "B", "C", "A"],
        }
        red = RedMetro(Lineas(datos_circ))
        self.assertTrue(red.es_circular("L1"))


class TestQuitarLinea(unittest.TestCase):
    """Pruebas de eliminación no destructiva de línea."""

    def setUp(self):
        self.datos = {
            "Linea 1": ["A", "B", "C"],
            "Linea 2": ["C", "D", "E"],
        }
        self.red = RedMetro(Lineas(self.datos))

    def test_quitar_linea_no_modifica_original(self):
        red_nueva = self.red.quitar_linea("Linea 1")
        # La original sigue teniendo 2 líneas
        self.assertEqual(self.red.lineas.numero_lineas(), 2)
        # La nueva tiene 1 línea
        self.assertEqual(red_nueva.lineas.numero_lineas(), 1)

    def test_quitar_linea_conserva_estaciones_exclusivas(self):
        red_nueva = self.red.quitar_linea("Linea 1")
        estaciones = red_nueva.estaciones.nombres_estaciones()
        # A y B eran exclusivas de Linea 1, pero quitar una linea solo
        # elimina sus conexiones, no sus estaciones.
        self.assertIn("A", estaciones)
        self.assertIn("B", estaciones)
        self.assertIn("C", estaciones)
        self.assertEqual(red_nueva.estaciones.numero_estaciones(), 5)
        self.assertEqual(red_nueva.numero_componentes(), 3)
        self.assertEqual(red_nueva.lineas_de_estacion("A"), set())
        self.assertEqual(red_nueva.lineas_de_estacion("B"), set())

    def test_quitar_linea_inexistente(self):
        with self.assertRaises(LineaNoExistenteError):
            self.red.quitar_linea("Linea 99")


class TestCriticidad(unittest.TestCase):
    """Pruebas de la métrica de criticidad."""

    def test_criticidad_linea_con_estaciones_aisladas(self):
        # Quitar una línea conserva sus estaciones y puede dejarlas aisladas.
        datos = {
            "L1": ["A", "B", "C"],
            "L2": ["B", "D", "E"],
        }
        red = RedMetro(Lineas(datos))
        # Original: A-B-C y B-D-E -> 1 componente.
        # Sin L1: A queda aislada, C queda aislada y B-D-E queda conectado.
        # criticidad = 3 - 1 = 2
        self.assertEqual(red.criticidad_linea("L1"), 2.0)

    def test_criticidad_linea_no_critica(self):
        datos = {
            "L1": ["A", "B"],
            "L2": ["A", "B"],
        }
        red = RedMetro(Lineas(datos))
        self.assertEqual(red.criticidad_linea("L1"), 0.0)

    def test_criticidad_linea_critica(self):
        # Tres líneas: L1 y L3 solo conectadas a través de L2
        datos = {
            "L1": ["A", "B"],
            "L2": ["B", "C"],
            "L3": ["C", "D"],
        }
        red = RedMetro(Lineas(datos))
        # Original: A-B-C-D = 1 componente
        # Sin L2: L1=[A,B], L3=[C,D] = 2 componentes
        # criticidad = 2 - 1 = 1
        self.assertEqual(red.criticidad_linea("L2"), 1.0)
        self.assertEqual(red.lineas_criticas(), ["L1", "L2", "L3"])

    def test_criticidad_linea_inexistente(self):
        red = RedMetro(Lineas({"L1": ["A", "B"]}))
        with self.assertRaises(LineaNoExistenteError):
            red.criticidad_linea("Fantasma")


class TestControladorConsultas(unittest.TestCase):
    """Pruebas de datos preparados para la vista Consultas."""

    def setUp(self):
        datos = {
            "Linea 1": ["A", "B", "C", "D"],
            "Linea 2": ["E", "F"],
            "Linea 3": ["G", "H", "I", "G"],
        }
        self.controlador = Controlador()
        self.controlador._red = RedMetro(Lineas(datos))

    def test_obtener_linea_mas_larga_presentacion(self):
        linea = self.controlador.obtener_linea_mas_larga_presentacion()
        self.assertEqual(linea["nombre_original"], "Linea 1")
        self.assertEqual(linea["cantidad"], 4)

    def test_obtener_linea_mas_corta_presentacion(self):
        linea = self.controlador.obtener_linea_mas_corta_presentacion()
        self.assertEqual(linea["nombre_original"], "Linea 2")
        self.assertEqual(linea["cantidad"], 2)


if __name__ == "__main__":
    unittest.main()
