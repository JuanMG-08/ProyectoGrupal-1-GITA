from collections import Counter

import G1_catalogo
import G2_algoritmo_de_coincidencias
import G4_interfaz_preferencias


def Playlist_en_Spotify(datos, exportar=False):

    # Obtener las valoraciones del usuario
    valoraciones = G4_interfaz_preferencias.CrearPreferencias(datos)

    favoritas = valoraciones["gustan"]

    if not favoritas:
        print("No hay canciones favoritas.")
        return

    # Pesos provisionales del código 2
    pesos = G2_algoritmo_de_coincidencias.pesos

    # Obtener las características más frecuentes
    # de las canciones favoritas
    preferencias = {}

    for caracteristica in pesos:
        valores = [datos[cancion].get(caracteristica)
                   for cancion in favoritas]

        valores = [v for v in valores
                   if v not in (None, "", "Desconocido", "Desconocida")]

        if valores:
            preferencias[caracteristica] = Counter(valores).most_common(1)[0][0]

    if not preferencias:
        print("No se han podido determinar las preferencias.")
        return

    # Generar la playlist
    playlist = G2_algoritmo_de_coincidencias.crearPlaylist(
        datos, preferencias, pesos
    )

    # Excluir las canciones rechazadas
    # y limitar la prueba a 20 canciones
    playlist = [c for c in playlist
                if c not in valoraciones["no_gustan"]
                and datos[c]["Enlace"]][:20]

    # Convertir los títulos en identificadores de Spotify
    ids = [datos[c]["Enlace"].split("/")[-1]
           for c in playlist]

    print("Preferencias:", preferencias)
    print("Playlist:", playlist)

    # Exportar la playlist a Spotify
    if exportar and ids:
        import G5_Playlist_a_Spotify

        G5_Playlist_a_Spotify.Playlist_a_Spotify(
            ids, "Playlist de prueba"
        )


if __name__ == "__main__":
    Playlist_en_Spotify(G1_catalogo.catalogo, exportar=False)
