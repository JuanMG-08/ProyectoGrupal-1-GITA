#Alberto
"""Recomendador por contenido para las valoraciones de G4. Solo usa Python estándar.

    canciones = recomendar(catalogo, valoraciones, n=20, modo="parecidas")

El resultado son claves del catálogo. Para consultar las puntuaciones y los pesos
ajustados, usa clasificar(catalogo, valoraciones, modo=...).
"""

import csv
from itertools import combinations, product
from math import exp, isfinite, sqrt
from pathlib import Path
from statistics import mean, quantiles


# Pesos iniciales por grupo. Las 14 medidas de timbre comparten un solo peso.
pesos = {
    "Genero": 0.26,
    "Artista": 0.14,
    "Ritmo": 0.20,
    "Timbre": 0.20,
    "Intensidad": 0.09,
    "Anio": 0.07,
    "Duracion_min": 0.04,
}

# "diferentes" penaliza alejarse de las rechazadas (lectura literal).
# "parecidas" penaliza parecerse a las rechazadas.
MODO_RECHAZO = "diferentes"
PENALIZACION = 0.65

# Usamos los nombres de G1 para los campos del catálogo y los del CSV para el resto.
GRUPOS = {
    "Ritmo": ("BPM", "onset_rate", "percussive_ratio"),
    "Timbre": ("spectral_centroid_mean", "spectral_flatness_mean")
              + tuple(f"mfcc{i}_mean" for i in range(2, 14)),
    "Intensidad": ("Volumen_dB", "rms_std"),
    "Anio": ("Anio",),
    "Duracion_min": ("Duracion_min",),
}
COLUMNAS = [campo for grupo in GRUPOS.values() for campo in grupo]
IGNORAR = {"", "desconocido", "desconocida", "none", "nan", "n/a"}


def _numero(valor):
    try:
        x = float(valor)
        return x if isfinite(x) else None
    except (TypeError, ValueError):
        return None


def _etiquetas(texto):
    return {x.strip().casefold() for x in (texto or "").split(",")} - IGNORAR


def _id(enlace):
    return (enlace or "").split("?")[0].rstrip("/").split("/")[-1]


def _preparar(catalogo, archivo_csv):
    # G1 guarda un resumen. Recuperamos el resto por ID, sin fiarnos del título.
    ruta = Path(archivo_csv) if archivo_csv else Path(__file__).with_name("tracks.csv")
    filas = {}
    if archivo_csv or ruta.exists():
        with ruta.open(encoding="utf-8-sig", newline="") as f:
            filas = {fila["track_id"]: fila for fila in csv.DictReader(f)}

    fichas = {}
    for titulo, datos in catalogo.items():
        identificador = datos.get("track_id") or _id(datos.get("Enlace"))
        fila = filas.get(identificador, {})
        info = {**datos, **fila}
        generos = (info.get("artist_genres") or info.get("artist_main_genre")
                   or info.get("Genero"))
        artistas = info.get("all_artists") or info.get("artist_name") or info.get("Artista")
        ficha = {
            "grabacion": info.get("isrc") or identificador or titulo,
            "Genero": _etiquetas(generos),
            "Artista": _etiquetas(artistas),
        }
        for campo in COLUMNAS:
            ficha[campo] = _numero(info.get(campo))
        if not ficha["BPM"]:
            ficha["BPM"] = _numero(info.get("deezer_bpm"))
        fichas[titulo] = ficha

    # Escalas robustas: una diferencia en dB no se mide igual que una en BPM.
    # El rango intercuartílico evita que unos pocos valores extremos dominen.
    for campo in COLUMNAS:
        valores = [f[campo] for f in fichas.values() if f[campo] is not None]
        if len(valores) < 2:
            continue
        q1, mediana, q3 = quantiles(valores, n=4, method="inclusive")
        escala = (q3 - q1) / 1.349 or (max(valores) - min(valores)) / 2 or 1
        for ficha in fichas.values():
            if ficha[campo] is not None:
                ficha[campo] = (ficha[campo] - mediana) / escala
    return fichas


def _similitudes(a, b):
    """Similitud de 0 a 1 por grupo. None significa que no hay datos comunes."""
    resultado = {}
    for nombre in ("Genero", "Artista"):
        x, y = a[nombre], b[nombre]
        if not x or not y:
            resultado[nombre] = None
        else:
            resultado[nombre] = len(x & y) / sqrt(len(x) * len(y))

    for grupo, campos in GRUPOS.items():
        distancias = [(a[c] - b[c]) ** 2 for c in campos
                      if a[c] is not None and b[c] is not None]
        # Distancias pequeñas dan valores cercanos a 1. Cada grupo aporta
        # una sola similitud independientemente del número de columnas.
        resultado[grupo] = (exp(-0.5 * sum(distancias) / len(distancias))
                            if distancias else None)
    return resultado


def _normalizar(base):
    if set(base) - set(pesos):
        raise ValueError("Se ha indicado un grupo de características desconocido.")
    if any(not isfinite(p) or p < 0 for p in base.values()) or sum(base.values()) <= 0:
        raise ValueError("Los pesos deben ser finitos, no negativos y sumar más de cero.")
    total = sum(base.values())
    return {k: v / total for k, v in base.items()}


def calcular_pesos(favoritas, rechazadas, pesos_base=None):
    """Ajusta los pesos usando fichas preparadas, sin alterar los iniciales."""
    base = _normalizar(pesos if pesos_base is None else pesos_base)
    if len(favoritas) < 2 or not rechazadas:
        return base

    # Un rasgo distingue los gustos si las favoritas se parecen más entre sí
    # en ese rasgo que a las rechazadas. Con pocos votos el ajuste es suave.
    iguales = [_similitudes(a, b) for a, b in combinations(favoritas, 2)]
    opuestas = [_similitudes(a, b) for a, b in product(favoritas, rechazadas)]
    for grupo in base:
        bien = [s[grupo] for s in iguales if s[grupo] is not None]
        mal = [s[grupo] for s in opuestas if s[grupo] is not None]
        if bien and mal:
            evidencia = min(len(favoritas) - 1, len(rechazadas), len(bien), len(mal))
            confianza = evidencia / (evidencia + 3)
            base[grupo] *= 1 + confianza * (mean(bien) - mean(mal))
    return _normalizar(base)


def _parecido(a, b, ponderaciones):
    detalles = _similitudes(a, b)
    # No se premia que ambas tengan desconocido el artista o el género.
    # Si faltan medidas numéricas, se limita cuánto pueden influir las demás.
    total = 0.0
    disponible = 0.0
    for grupo, peso in ponderaciones.items():
        if detalles[grupo] is not None:
            total += peso * detalles[grupo]
            disponible += peso
    if disponible == 0:
        return None
    return total / max(disponible, 0.75)


def clasificar(catalogo, valoraciones, *, pesos_base=None, modo=MODO_RECHAZO,
               archivo_csv=None, penalizacion=PENALIZACION):
    """Devuelve (lista de pares título/puntuación, pesos utilizados).

    La puntuación ordena las canciones y no es una probabilidad de acierto.
    Se puede indicar una ruta de CSV si no está al lado de este módulo.
    """
    if modo not in ("parecidas", "diferentes"):
        raise ValueError("El modo debe ser 'parecidas' o 'diferentes'.")
    if not 0 <= penalizacion <= 1:
        raise ValueError("La penalización debe estar entre 0 y 1.")

    fichas = _preparar(catalogo, archivo_csv)
    # Si una grabación recibe votos contradictorios, prevalece el rechazo.
    def recoger(clave):
        return {fichas[t]["grabacion"]: fichas[t]
                for t in valoraciones.get(clave, []) if t in fichas}

    no = recoger("no_gustan")
    si = {k: v for k, v in recoger("gustan").items() if k not in no}
    favoritas, rechazadas = list(si.values()), list(no.values())
    ajustados = calcular_pesos(favoritas, rechazadas, pesos_base)
    if not favoritas:
        return [], ajustados

    def comparar(candidata, referencias):
        valores = [_parecido(candidata, ref, ajustados) for ref in referencias]
        return [v for v in valores if v is not None]

    mejores = {}
    for titulo, candidata in fichas.items():
        codigo = candidata["grabacion"]
        if codigo in si or codigo in no:
            continue
        afinidades = sorted(comparar(candidata, favoritas), reverse=True)
        if not afinidades or afinidades[0] <= 0:
            continue
        # Se conserva la afinidad con gustos distintos, sin promediar todo
        # el perfil en un solo estilo. Se usan hasta tres favoritas cercanas.
        cercanas = afinidades[:3]
        nota = 0.7 * cercanas[0] + 0.3 * sum(cercanas) / len(cercanas)
        negativas = comparar(candidata, rechazadas)
        if negativas:
            similitud = max(negativas)
            motivo_penalizacion = similitud if modo == "parecidas" else 1 - similitud
            nota *= 1 - penalizacion * motivo_penalizacion
        if nota > 0 and (codigo not in mejores or nota > mejores[codigo][1]):
            mejores[codigo] = (titulo, nota)

    orden = sorted(mejores.values(), key=lambda par: (-par[1], par[0].casefold()))
    return orden, ajustados


def recomendar(catalogo, valoraciones, n=20, *, pesos_base=None,
               modo=MODO_RECHAZO, archivo_csv=None, penalizacion=PENALIZACION):
    """Devuelve como máximo n títulos nuevos, ordenados por afinidad."""
    if not isinstance(n, int) or n < 0:
        raise ValueError("n debe ser un entero no negativo.")
    orden, _ = clasificar(catalogo, valoraciones, pesos_base=pesos_base,
                          modo=modo, archivo_csv=archivo_csv, penalizacion=penalizacion)
    return [titulo for titulo, _ in orden[:n]]
