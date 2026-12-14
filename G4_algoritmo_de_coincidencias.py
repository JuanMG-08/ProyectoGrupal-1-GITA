from statistics import pstdev


def crearPlaylist(catalogo_, preferencias_, pesos_):
    # Para medir "cerca" en las características numéricas necesitamos la desviación del catálogo
    desviaciones = {}
    for caracteristica, valor in preferencias_.items():
        if isinstance(valor, (int, float)):         # si la preferencia es un número, es una característica numérica
            datos = [c[caracteristica] for c in catalogo_.values() if c.get(caracteristica) is not None] #cercania = max(0, 1 - |dato - valor| / desviación)
            desviaciones[caracteristica] = pstdev(datos)

    puntos = {}
    for cancion in catalogo_:
        puntos[cancion] = 0

    for cancion in catalogo_:
        for caracteristica, valor in preferencias_.items():
            dato = catalogo_[cancion].get(caracteristica)
            if dato is None:                        # a la canción le falta este dato
                continue

            if caracteristica in desviaciones:      # numérica: puntúa según lo cerca que esté
                cercania = max(0, 1 - abs(dato - valor) / desviaciones[caracteristica])
                puntos[cancion] += pesos_[caracteristica] * cercania
            elif dato == valor:                     # texto: puntúa solo si coincide
                puntos[cancion] += pesos_[caracteristica]

    canciones_ordenadas = dict(sorted(puntos.items(), key=lambda item: item[1], reverse=True))
    Playlist = list(canciones_ordenadas)

    return Playlist
