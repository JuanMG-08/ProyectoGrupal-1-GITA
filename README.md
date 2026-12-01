Normas: (añadan sus ideas)

1. Vale usar IA (Claude es el mejor), pero el código lo tiene que escribir cada uno, y sobre todo saber que está escribiendo.

2. Todos el código tiene que ir acompañado de comentarios explicando las partes complicadas que otros compañeros no pueden entender a simple vista.
   Para que así cuando lo lean lo puedan entender, y ayudará al presentar.

3. Apliquen las Best Practices. (puesto que esto ya no es un código solo para uno mismo)
   Aquí tienen una guía: https://gist.github.com/ruimaranhao/4e18cbe3dad6f68040c32ed6709090a3



Recomendaciones:
Vamos a tener que usar varios diccionarios, algunos los crean y otros los usan. Así que nos tenemos que poner de acuerdo en qué formato tendrán.

Yo he estado viendo varias alternativas (con Claude) y la que más me ha gustado es la siguiente manera (a ver que os parece):

(Meteos dentro del archivo para ver bien el formato).

catalogo = {
    "miVida": {"Genero": "Blue", "Artista": "Pablo"},
    "Maxibo": {"Genero": "Pop", "Artista": "DadyYankee"},
}

preferencias = {"Genero": "Blue", "Artista": "Pablo"} 

pesos = {"Genero": 0.5, "Artista": 1}

