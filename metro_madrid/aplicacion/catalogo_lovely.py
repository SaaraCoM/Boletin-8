# ============================================================================
# catalogo_lovely.py - Datos visuales y geograficos del estilo Lovely
# ============================================================================


class CatalogoLovelyMetro:
    """Centraliza nombres visibles, colores y coordenadas de la interfaz."""

    COLORES_LINEAS = {
        "L1": "#3DAEE9",
        "L2": "#E2231A",
        "L3": "#FFD800",
        "L4": "#824C1B",
        "L5": "#9ACA3C",
        "L6": "#9E9E9E",
        "L7": "#F58220",
        "L8": "#EC619F",
        "L9": "#A4438D",
        "L10": "#003C8F",
        "L11": "#0098D8",
        "L12": "#A49800",
        "ML1": "#55B7D9",
        "ML2": "#8A4FB0",
        "ML3": "#C35AA4",
        "R": "#0065BD",
    }

    COLORES_EXTRA = [
        "#00A676",
        "#F59E0B",
        "#7C3AED",
        "#0EA5E9",
        "#DC2626",
        "#64748B",
    ]

    COORDENADAS = {
        "Chamartín": (40.4720, -3.6822),
        "Pinar de Chamartín": (40.4801, -3.6668),
        "Cuatro Caminos": (40.4470, -3.7036),
        "Tribunal": (40.4267, -3.7026),
        "Gran Vía": (40.4203, -3.7058),
        "Sol": (40.4170, -3.7035),
        "Tirso de Molina": (40.4128, -3.7050),
        "Antón Martín": (40.4117, -3.6995),
        "Atocha": (40.4068, -3.6907),
        "Atocha – Renfe": (40.4068, -3.6907),
        "Estación del Arte": (40.4088, -3.6945),
        "Pacífico": (40.4012, -3.6772),
        "Valdecarros": (40.3548, -3.6020),
        "Quevedo": (40.4329, -3.7046),
        "Bilbao": (40.4296, -3.7016),
        "Banco de España": (40.4190, -3.6940),
        "Retiro": (40.4185, -3.6892),
        "Príncipe de Vergara": (40.4258, -3.6786),
        "Moncloa": (40.4350, -3.7191),
        "Argüelles": (40.4307, -3.7155),
        "Plaza España": (40.4234, -3.7124),
        "Plaza de España": (40.4234, -3.7124),
        "Callao": (40.4200, -3.7065),
        "Lavapiés": (40.4093, -3.7022),
        "Embajadores": (40.4046, -3.7034),
        "Legazpi": (40.3917, -3.6952),
        "San Bernardo": (40.4280, -3.7080),
        "Alonso Martínez": (40.4267, -3.6968),
        "Gregorio Marañón": (40.4387, -3.6915),
        "Goya": (40.4238, -3.6810),
        "Avenida de América": (40.4378, -3.6779),
        "Casa de Campo": (40.4019, -3.7497),
        "Ópera": (40.4180, -3.7100),
        "Chueca": (40.4226, -3.6988),
        "Diego de León": (40.4337, -3.6781),
        "Príncipe Pío": (40.4205, -3.7202),
        "Pitis": (40.4860, -3.7320),
        "Cartagena": (40.4400, -3.6680),
        "Pueblo Nuevo": (40.4313, -3.6315),
        "Estadio Metropolitano": (40.4365, -3.5993),
        "Nuevos Ministerios": (40.4460, -3.6925),
        "Colombia": (40.4555, -3.6815),
        "Pinar del Rey": (40.4685, -3.6488),
        "Mar de Cristal": (40.4660, -3.6515),
        "Feria de Madrid": (40.4639, -3.6176),
        "Aeropuerto T1-T2-T3": (40.4719, -3.5704),
        "Barajas": (40.4758, -3.5825),
        "Aeropuerto T4": (40.4918, -3.5933),
        "Paco de Lucía": (40.4970, -3.7080),
        "Arganda del Rey": (40.3015, -3.4400),
        "Hospital Infanta Sofía": (40.5650, -3.6260),
        "Puerta del Sur": (40.3470, -3.8120),
        "Plaza Castilla": (40.4669, -3.6892),
        "Cuzco": (40.4584, -3.6890),
        "Santiago Bernabéu": (40.4516, -3.6904),
        "Canal": (40.4383, -3.7043),
        "Manuel Becerra": (40.4279, -3.6693),
        "Sainz de Baranda": (40.4150, -3.6695),
        "Conde de Casal": (40.4067, -3.6706),
        "Méndez Álvaro": (40.3954, -3.6781),
        "Oporto": (40.3885, -3.7315),
        "Laguna": (40.3992, -3.7442),
        "Plaza Elíptica": (40.3846, -3.7182),
        "Ventas": (40.4309, -3.6637),
        "Sevilla": (40.4181, -3.6993),
        "La Latina": (40.4113, -3.7080),
        "Puerta de Toledo": (40.4071, -3.7110),
        "Acacias": (40.4038, -3.7066),
        "Pirámides": (40.4026, -3.7114),
        "Marqués de Vadillo": (40.3973, -3.7159),
        "Aluche": (40.3856, -3.7608),
        "Alameda de Osuna": (40.4576, -3.5875),
        "Canillejas": (40.4494, -3.6096),
        "Ciudad Lineal": (40.4380, -3.6380),
        "Núñez de Balboa": (40.4328, -3.6795),
        "Colón": (40.4254, -3.6892),
        "Serrano": (40.4253, -3.6866),
        "Velázquez": (40.4250, -3.6827),
    }

    ALIAS_COORDENADAS = {
        "Plaza España": "Plaza de España",
        "Atocha": "Atocha – Renfe",
    }

    @classmethod
    def id_linea(cls, nombre_linea: str) -> str:
        texto = nombre_linea.strip()
        normalizado = texto.lower()
        normalizado = normalizado.replace("línea", "linea")

        if normalizado == "ramal":
            return "R"

        if "ml" in normalizado:
            numero_ml = cls._extraer_numero_despues_de(normalizado, "ml")
            if numero_ml:
                return "ML" + numero_ml

        numero = cls._extraer_primer_numero(normalizado)
        if numero:
            return "L" + numero

        return texto.upper()

    @classmethod
    def color_linea(cls, nombre_linea: str) -> str:
        identificador = cls.id_linea(nombre_linea)
        if identificador in cls.COLORES_LINEAS:
            return cls.COLORES_LINEAS[identificador]

        indice = 0
        for caracter in identificador:
            indice += ord(caracter)
        return cls.COLORES_EXTRA[indice % len(cls.COLORES_EXTRA)]

    @classmethod
    def orden_linea(cls, nombre_linea: str):
        identificador = cls.id_linea(nombre_linea)
        if identificador.startswith("L") and identificador[1:].isdigit():
            return (0, int(identificador[1:]))
        if identificador.startswith("ML") and identificador[2:].isdigit():
            return (1, int(identificador[2:]))
        if identificador == "R":
            return (2, 0)
        return (3, identificador)

    @classmethod
    def nombre_visible_linea(
        cls, nombre_linea: str, estaciones: list, circular: bool
    ) -> str:
        identificador = cls.id_linea(nombre_linea)

        if identificador.startswith("L") and identificador[1:].isdigit():
            prefijo = "Línea " + identificador[1:]
        elif identificador.startswith("ML"):
            prefijo = "Metro Ligero " + identificador[2:]
        elif identificador == "R":
            prefijo = "Ramal"
        else:
            prefijo = nombre_linea

        if circular:
            return prefijo + " · Circular"

        visibles = cls.estaciones_visibles(estaciones, circular)
        if len(visibles) >= 2:
            return prefijo + " · " + visibles[0] + " - " + visibles[-1]
        return prefijo

    @classmethod
    def estaciones_visibles(cls, estaciones: list, circular: bool) -> list:
        visibles = list(estaciones)
        if circular and len(visibles) > 1 and visibles[0] == visibles[-1]:
            visibles = visibles[:-1]
        return visibles

    @classmethod
    def coordenada_estacion(cls, estacion: str):
        if estacion in cls.COORDENADAS:
            return cls.COORDENADAS[estacion]
        if estacion in cls.ALIAS_COORDENADAS:
            alias = cls.ALIAS_COORDENADAS[estacion]
            return cls.COORDENADAS.get(alias)
        return None

    @classmethod
    def coordenadas_disponibles(cls) -> dict:
        copia = {}
        for estacion in cls.COORDENADAS:
            copia[estacion] = cls.COORDENADAS[estacion]
        return copia

    @classmethod
    def _extraer_primer_numero(cls, texto: str) -> str:
        actual = ""
        for caracter in texto:
            if caracter.isdigit():
                actual += caracter
            elif actual:
                return actual
        return actual

    @classmethod
    def _extraer_numero_despues_de(cls, texto: str, marca: str) -> str:
        posicion = texto.find(marca)
        if posicion == -1:
            return ""

        actual = ""
        indice = posicion + len(marca)
        while indice < len(texto):
            caracter = texto[indice]
            if caracter.isdigit():
                actual += caracter
            elif actual:
                return actual
            indice += 1
        return actual
