import os
import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth
from spotipy.cache_handler import MemoryCacheHandler
load_dotenv()   # Carga las claves client_id y client_secret desde el archivo .env

def Playlist_a_Spotify(canciones, nombrePlaylist):
    # Iniciar sesión en Spotify
    sp = spotipy.Spotify(
        auth_manager=SpotifyOAuth(
            client_id=os.environ["SPOTIPY_CLIENT_ID"],
            client_secret=os.environ["SPOTIPY_CLIENT_SECRET"],
            redirect_uri="http://127.0.0.1:8080/callback",
            scope="playlist-modify-public playlist-modify-private",
            cache_handler=MemoryCacheHandler(),  # El token se guarda solo en memoria temporal
            show_dialog=True,                    # Siempre muestra la pantalla de login asi pueden usarlo varios usuarios
        )
    )

    nombrePlaylist = input("Introduce el nombre que le quieras poner a tu playlist: ")

    # Crear la playlist (vacía)
    playlist = sp.current_user_playlist_create(
        name= nombrePlaylist,
        public=False,                        #No la vuelve privada realmente, pero no se muestra en tu usuario, para hacerla privada de verdad hay que hacerlo manualmente
        description="Playlist generada automáticamente",
    )

    # Convertir cada ID en una URI y añadirlas a la playlist, que es basicamente añadirle spotify:track: a cada id
    uris = ["spotify:track:"+ i for i in canciones]

    for c in range(0,len(canciones),100):
        sp.playlist_add_items(playlist["id"], uris[c:c+100])

    # Mostrar el enlace
    print("Playlist creada:", playlist["external_urls"]["spotify"])
