#Juan


preferencias = {"Genero": "Blue", "Artista": "Pablo"}

catalogo = {                                                #Ejemplos
    "miVida": {"Genero": "Blue", "Artista": "Pablo"},
    "Maxibo": {"Genero": "Pop", "Artista": "DadyYankee"},
}

pesos = {"Genero" :0.5, "Artista" :1}

def crearPlaylist(catalogo_, preferencias_, pesos_):    #Creo una función para que simplemente importando el archivo podaís acceder a ella
    puntos = {}
    for cancion in catalogo_:               #Crea una diccionario con todas las canciones
        puntos[cancion] = 0                #Todas las canciones empiezan con 0 puntos

    for cancion in catalogo_:                                  #Para cada canción comprueba si coinciden las preferencias las características de la canción
        for caracteristica, valor in preferencias_.items():
            if catalogo_[cancion].get(caracteristica) == valor:     #.get por si alguna canción le falta alguna característica
                puntos[cancion] += pesos_[caracteristica]


    canciones_ordenadas = dict(sorted(puntos.items(), key=lambda item: item[1], reverse=True))   #Ordena el diccionario en función de las puntuaciones, orden descendente (reverse = True)
    Playlist = list(canciones_ordenadas)                         #Crea la Playlist cogiendo los keys (canciones) ya ordenadas en el dicionario

    return Playlist

print(crearPlaylist(catalogo, preferencias, pesos))      #Para probar
