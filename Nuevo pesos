from collections import Counter
from statistics import median, pstdev

GRUPOS_TEXTO = ("Genero", "Artista", "Album", "Tonalidad")
GRUPOS_NUMERO = ("Anio", "Popularidad", "Duracion_min", "BPM", "Volumen_dB")
DESCONOCIDOS = (None, "Desconocido", "Desconocida")


def frecuencias(canciones, grupo):
    """Fracción de canciones que tienen cada valor del grupo."""
    valores = [c.get(grupo) for c in canciones if c.get(grupo) not in DESCONOCIDOS]
    cuenta = Counter(valores)
    return {valor: n / len(canciones) for valor, n in cuenta.items()}


def valores_numericos(canciones, grupo):
    """Lista con los valores del grupo, saltándose las canciones sin dato."""
    return [c[grupo] for c in canciones if c.get(grupo) is not None]


def crear_perfil(catalogo, valoraciones):
    gustan = [catalogo[t] for t in valoraciones.get("gustan", [])]
    no_gustan = [catalogo[t] for t in valoraciones.get("no_gustan", [])]

    preferencias, pesos = {}, {}
    if not gustan:
        return preferencias, pesos

    # Características de texto: el valor que más aparece en las que gustan
    for grupo in GRUPOS_TEXTO:
        a_favor = frecuencias(gustan, grupo)
        en_contra = frecuencias(no_gustan, grupo)
        if not a_favor:
            continue

        puntos = {v: f - en_contra.get(v, 0) for v, f in a_favor.items()}
        mejor = max(puntos, key=puntos.get)
        preferencias[grupo] = mejor
        pesos[grupo] = max(puntos[mejor], 0)

    # Características numéricas: la mediana de las que gustan
    for grupo in GRUPOS_NUMERO:
        v_gustan = valores_numericos(gustan, grupo)
        v_catalogo = valores_numericos(catalogo.values(), grupo)
        if len(v_gustan) < 2 or len(v_catalogo) < 2:
            continue

        desv_catalogo = pstdev(v_catalogo)
        if desv_catalogo == 0:
            continue

        # Si las favoritas están más juntas que el catálogo, el peso es alto
        concentracion = 1 - pstdev(v_gustan) / desv_catalogo
        preferencias[grupo] = median(v_gustan)
        pesos[grupo] = max(concentracion, 0)

    return preferencias, pesos
