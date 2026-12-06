#Aquí se juntan todos los códigos
import G1_catalogo
import G2_algoritmo_de_coincidencias
import G3_pesos
import G4_interfaz_preferencias
import G5_Playlist_a_Spotify


def Playlist_en_Spotify(datos):
  catalogo = G1_catalogo.CrearCatalogo(datos)
  preferencias = G4_interfaz_preferencias.CrearPreferencias(datos)
  pesos = G3_pesos.pesos
  
  Playlist = G2_algoritmo_de_coincidencias(catalogo, preferencias, pesos)
  G5_Playlist_a_Spotify.Playslist_a_Spotify(Playlist, nombrePlaylist)


Playlist_en_Spotify(G1_catalogo.datos)
