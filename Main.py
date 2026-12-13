import G1_catalogo
import G2_interfaz_y_valoraciones
import G3_preferencias_y_pesos
import G4_algoritmo_de_coincidencias
import G5_Playlist_a_Spotify

TAMANIO_PLAYLIST = 20


def sacar_id(enlace):
    """'https://open.spotify.com/track/ABC123?si=xyz' -> 'ABC123'"""
    return enlace.split("?")[0].rstrip("/").split("/")[-1]


def main():
    catalogo = G1_catalogo.catalogo
    print("Canciones cargadas:", len(catalogo))

    # 1. El usuario valora canciones
    valoraciones = G2_interfaz_y_valoraciones.CrearPreferencias(catalogo)
    print("Te gustan:", valoraciones["gustan"])
    print("No te gustan:", valoraciones["no_gustan"])

    # 2. Se crea el perfil a partir de las valoraciones
    preferencias, pesos = G3_preferencias_y_pesos.crear_perfil(catalogo, valoraciones)
    if not preferencias:
        print("No hay suficientes datos para crear tu perfil.")
        return
    print("Preferencias:", preferencias)
    print("Pesos:", pesos)

    # 3. Se puntúa el catálogo y se ordena
    playlist = G4_algoritmo_de_coincidencias.crearPlaylist(catalogo, preferencias, pesos)

    # 4. Quitamos las ya valoradas y nos quedamos con las mejores
    ya_valoradas = set(valoraciones["gustan"]) | set(valoraciones["no_gustan"])
    playlist = [c for c in playlist if c not in ya_valoradas]
    playlist = playlist[:TAMANIO_PLAYLIST]

    # 5. Mostramos la playlist
    print("\nTu playlist:")
    for posicion, cancion in enumerate(playlist, start=1):
        print(f"{posicion}. {cancion} - {catalogo[cancion]['Artista']}")

    # 6. Pasamos de títulos a IDs de Spotify y la subimos
    ids = [sacar_id(catalogo[c]["Enlace"]) for c in playlist if catalogo[c]["Enlace"]]
    if not ids:
        print("Ninguna canción de la playlist tiene enlace de Spotify.")
        return

    nombre = input("\nNombre para tu playlist: ")
    G5_Playlist_a_Spotify.Playlist_a_Spotify(ids, nombre)


if __name__ == "__main__":
    main()
