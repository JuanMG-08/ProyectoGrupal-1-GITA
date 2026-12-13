import os
import spotipy
from dotenv import load_dotenv
from spotipy.oauth2 import SpotifyOAuth
from spotipy.cache_handler import MemoryCacheHandler

load_dotenv()


def Playlist_a_Spotify(ids, nombrePlaylist):
    sp = spotipy.Spotify(
        auth_manager=SpotifyOAuth(
            client_id=os.environ["SPOTIPY_CLIENT_ID"],
            client_secret=os.environ["SPOTIPY_CLIENT_SECRET"],
            redirect_uri="http://127.0.0.1:8080/callback",
            scope="playlist-modify-public playlist-modify-private",
            cache_handler=MemoryCacheHandler(),
            show_dialog=True,
        )
    )

    playlist = sp.current_user_playlist_create(
        name=nombrePlaylist,
        public=False,
        description="Playlist generada automáticamente",
    )

    # Spotify admite como máximo 100 canciones por llamada
    for i in range(0, len(ids), 100):
        sp.playlist_add_items(playlist["id"], ids[i:i + 100])

    print("Playlist creada:", playlist["external_urls"]["spotify"])
