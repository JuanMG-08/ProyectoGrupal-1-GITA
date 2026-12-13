#Jairo
'''
import json
import random
import tkinter as tk
import urllib.request
import urllib.parse
import webbrowser
from io import BytesIO
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
def CrearPreferencias(datos):
    # Prepara las canciones del catálogo que tengan enlace de Spotify.
    canciones = []
    for nombre, informacion in datos.items():
        enlace = informacion.get("Enlace", "").strip()
        if enlace:
            canciones.append({
                "Cancion": nombre,
                "Artista": informacion.get("Artista", "Desconocido"),
                "Enlace": enlace})
    resultados = {"gustan": [], "no_gustan": []}
    # Para mostrar una tanda de cinco canciones distintas se necesitan cinco.
    if len(canciones) < 5:
        messagebox.showerror(
            "No hay suficientes canciones",
            "El catálogo necesita al menos 5 canciones con enlace de Spotify.")
        return resultados
    canciones_mostradas = set()
    tanda_actual = []
    valoraciones = {}
    etiquetas_estado = {}
    imagenes = []
    ventana = tk.Tk()
    ventana.title("Descubre tu música")
    ventana.geometry("650x700")
    ventana.minsize(550, 500)
    panel = ttk.Frame(ventana, padding=18)
    panel.pack(fill="both", expand=True)
    ttk.Label(panel, text="Descubre tu música", font=("Arial", 19, "bold") ).pack(anchor="w")
    ttk.Label(panel, text="Escucha cada canción y dinos si te gusta.").pack(anchor="w", pady=(4, 10))

    progreso = ttk.Label(panel, text="")
    progreso.pack(anchor="w", pady=(0, 8))

    lista_canciones = ttk.Frame(panel)
    lista_canciones.pack(fill="both", expand=True)

    boton_siguiente = ttk.Button(panel, text="Enviar valoraciones")
    boton_siguiente.pack(anchor="e", pady=(10, 0))
    boton_siguiente.state(["disabled"])

    def obtener_portada(enlace_spotify):
        # Consulta Spotify para encontrar la imagen de portada de la canción.
        url_oembed = ("https://open.spotify.com/oembed?url="
            + urllib.parse.quote(enlace_spotify, safe=""))
        solicitud = urllib.request.Request( url_oembed,headers={"User-Agent": "Mozilla/5.0"})
      
        with urllib.request.urlopen(solicitud, timeout=5) as respuesta:
            datos_oembed = json.loads(respuesta.read().decode("utf-8"))
        # Descarga la imagen encontrada y la ajusta al tamaño de la tarjeta.
        solicitud_imagen = urllib.request.Request( datos_oembed["thumbnail_url"], headers={"User-Agent": "Mozilla/5.0"})

        with urllib.request.urlopen(solicitud_imagen, timeout=5) as respuesta:
            imagen = Image.open(BytesIO(respuesta.read()))
        imagen.thumbnail((90, 90))
        return ImageTk.PhotoImage(imagen)

    def valorar(nombre_cancion, gusta):
        # Registra el voto y permite cambiarlo antes de avanzar.
        valoraciones[nombre_cancion] = gusta
        etiquetas_estado[nombre_cancion].config(text="Te gusta" if gusta else "No te gusta")
        # Activa el botón solo después de valorar las cinco canciones.
        if len(valoraciones) == len(tanda_actual):
            boton_siguiente.state(["!disabled"])

    def comprobar_tanda():
        # Guarda cada título según la valoración que recibió.
        for cancion in tanda_actual:
            nombre = cancion["Cancion"]

            if valoraciones[nombre]:
                resultados["gustan"].append(nombre)
            else:
                resultados["no_gustan"].append(nombre)

        # Termina cuando el usuario ha marcado cinco canciones como favoritas.
        if len(resultados["gustan"]) >= 5:
            messagebox.showinfo(
                "¡Listo!",
                "Ya tenemos cinco canciones que te gustan.")
            ventana.destroy()
            return
        # Comprueba que queden cinco canciones nuevas para la siguiente tanda.
        disponibles = [
            cancion for cancion in canciones
            if cancion["Cancion"] not in canciones_mostradas]

        if len(disponibles) < 5:
            messagebox.showinfo(
                "Catálogo terminado",
                "No quedan cinco canciones nuevas. "
                "Se guardarán las valoraciones recogidas.")
            ventana.destroy()
            return
        mostrar_tanda()
    def mostrar_tanda():
        nonlocal tanda_actual, valoraciones, etiquetas_estado
        # Borra de la ventana las tarjetas de la tanda anterior.
        for elemento in lista_canciones.winfo_children():
            elemento.destroy()
        # Elige cinco canciones que nunca se hayan mostrado.
        disponibles = [
            cancion for cancion in canciones
            if cancion["Cancion"] not in canciones_mostradas]
        tanda_actual = random.sample(disponibles, 5)
        # Marca los títulos como mostrados para que no vuelvan a salir.
        canciones_mostradas.update(cancion["Cancion"] for cancion in tanda_actual)

        valoraciones = {}
        etiquetas_estado = {}
        progreso.config(text=f"Canciones que te gustan: {len(resultados['gustan'])} de 5")

        for numero, cancion in enumerate(tanda_actual, start=1):
            # Crea una tarjeta individual para cada canción.
            tarjeta = ttk.LabelFrame( lista_canciones, text=f"Canción {numero}", padding=8)
            tarjeta.pack(fill="x", pady=4)
            contenido = ttk.Frame(tarjeta)
            contenido.pack(fill="x")

            # Intenta mostrar la portada de Spotify.
            try:
                portada = obtener_portada(cancion["Enlace"])
                imagenes.append(portada)
                ttk.Label(contenido,image=portada).pack(side="left", padx=(0, 12))
            except Exception:
                # Si falla la descarga, muestra el resto de datos igualmente.
                ttk.Label(contenido, text="Sin portada", width=12).pack(side="left", padx=(0, 12))
            datos_cancion = ttk.Frame(contenido)
            datos_cancion.pack(side="left", fill="x", expand=True)
            # Muestra solo el título y el artista.
            ttk.Label(datos_cancion, text=cancion["Cancion"], font=("Arial", 11, "bold")).pack(anchor="w")
            ttk.Label(datos_cancion,text=f"Artista: {cancion['Artista']}").pack(anchor="w", pady=(3, 5))

            # Abre el enlace de Spotify en el navegador o aplicación predeterminados.
            ttk.Button( datos_cancion, text="Escuchar en Spotify", command=lambda url=cancion["Enlace"]: webbrowser.open(url)).pack(anchor="w")

            botones = ttk.Frame(tarjeta)
            botones.pack(anchor="e", pady=(6, 0))

            estado = ttk.Label(botones, text="Sin valorar")
            estado.pack(side="left", padx=8)
            etiquetas_estado[cancion["Cancion"]] = estado
            # Registra si al usuario le gusta o no la canción.
            ttk.Button(botones,text="Me gusta", command=lambda nombre=cancion["Cancion"]: valorar(nombre, True)).pack(side="left", padx=3)
            ttk.Button( botones, text="No me gusta", command=lambda nombre=cancion["Cancion"]: valorar(nombre, False)).pack(side="left", padx=3)

        boton_siguiente.config(command=comprobar_tanda)
        boton_siguiente.state(["disabled"])
    # Si el usuario cierra la ventana, se conservan las valoraciones recogidas.
    ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)
    mostrar_tanda()
    ventana.mainloop()

    # Devuelve los títulos para que el módulo de pesos los consulte en el catálogo.
    return resultados
    '''
import json
import random
import tkinter as tk
import urllib.request
import urllib.parse
import webbrowser
from io import BytesIO
from tkinter import ttk, messagebox

from PIL import Image, ImageTk


def CrearPreferencias(datos):
    # Prepara las canciones del catálogo que tengan enlace de Spotify.
    canciones = []

    for nombre, informacion in datos.items():
        enlace = informacion.get("Enlace", "").strip()

        if enlace:
            canciones.append({
                "Cancion": nombre,
                "Artista": informacion.get("Artista", "Desconocido"),
                "Enlace": enlace
            })

    resultados = {
        "gustan": [],
        "no_gustan": []
    }

    if len(canciones) < 5:
        messagebox.showerror(
            "No hay suficientes canciones",
            "El catálogo necesita al menos 5 canciones con enlace de Spotify."
        )
        return resultados

    canciones_mostradas = set()
    tanda_actual = []
    valoraciones = {}
    etiquetas_estado = {}
    imagenes = []

    ventana = tk.Tk()
    ventana.title("Descubre tu música")
    ventana.geometry("760x540")
    ventana.resizable(False, False)

    panel = ttk.Frame(ventana, padding=8)
    panel.pack(fill="both", expand=True)

    ttk.Label(
        panel,
        text="Descubre tu música",
        font=("Arial", 16, "bold")
    ).pack(anchor="w")

    ttk.Label(
        panel,
        text="Escucha cada canción y dinos si te gusta."
    ).pack(anchor="w", pady=(2, 5))

    progreso = ttk.Label(panel, text="")
    progreso.pack(anchor="w", pady=(0, 5))

    # Crea el área desplazable para las tarjetas.
    contenedor_lista = ttk.Frame(panel)
    contenedor_lista.pack(fill="both", expand=True)

    lienzo = tk.Canvas(contenedor_lista, highlightthickness=0)
    barra_desplazamiento = ttk.Scrollbar(
        contenedor_lista,
        orient="vertical",
        command=lienzo.yview
    )

    lienzo.configure(yscrollcommand=barra_desplazamiento.set)

    barra_desplazamiento.pack(side="right", fill="y")
    lienzo.pack(side="left", fill="both", expand=True)

    lista_canciones = ttk.Frame(lienzo)
    ventana_lista = lienzo.create_window(
        (0, 0),
        window=lista_canciones,
        anchor="nw"
    )

    def actualizar_area_desplazable(event=None):
        lienzo.configure(scrollregion=lienzo.bbox("all"))

    def ajustar_ancho_tarjetas(event):
        lienzo.itemconfigure(ventana_lista, width=event.width)

    lista_canciones.bind("<Configure>", actualizar_area_desplazable)
    lienzo.bind("<Configure>", ajustar_ancho_tarjetas)

    # Permite desplazarse con la rueda del ratón.
    def desplazar_rueda(event):
        lienzo.yview_scroll(int(-event.delta / 120), "units")

    def desplazar_rueda_linux_arriba(event):
        lienzo.yview_scroll(-1, "units")

    def desplazar_rueda_linux_abajo(event):
        lienzo.yview_scroll(1, "units")

    lienzo.bind_all("<MouseWheel>", desplazar_rueda)
    lienzo.bind_all("<Button-4>", desplazar_rueda_linux_arriba)
    lienzo.bind_all("<Button-5>", desplazar_rueda_linux_abajo)

    boton_siguiente = ttk.Button(panel, text="Enviar valoraciones")
    boton_siguiente.pack(anchor="e", pady=(5, 0))
    boton_siguiente.state(["disabled"])

    def obtener_portada(enlace_spotify):
        # Consulta Spotify para encontrar la portada de la canción.
        url_oembed = (
            "https://open.spotify.com/oembed?url="
            + urllib.parse.quote(enlace_spotify, safe="")
        )

        solicitud = urllib.request.Request(
            url_oembed,
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(solicitud, timeout=5) as respuesta:
            datos_oembed = json.loads(respuesta.read().decode("utf-8"))

        # Descarga y reduce la portada.
        solicitud_imagen = urllib.request.Request(
            datos_oembed["thumbnail_url"],
            headers={"User-Agent": "Mozilla/5.0"}
        )

        with urllib.request.urlopen(solicitud_imagen, timeout=5) as respuesta:
            imagen = Image.open(BytesIO(respuesta.read()))

        imagen.thumbnail((55, 55))
        return ImageTk.PhotoImage(imagen)

    def valorar(nombre_cancion, gusta):
        # Guarda el voto y permite cambiarlo antes de avanzar.
        valoraciones[nombre_cancion] = gusta
        etiquetas_estado[nombre_cancion].config(
            text="Te gusta" if gusta else "No te gusta"
        )

        # Activa el botón cuando se han valorado todas las canciones.
        if len(valoraciones) == len(tanda_actual):
            boton_siguiente.state(["!disabled"])

    def comprobar_tanda():
        # Guarda cada título según su valoración.
        for cancion in tanda_actual:
            nombre = cancion["Cancion"]

            if valoraciones[nombre]:
                resultados["gustan"].append(nombre)
            else:
                resultados["no_gustan"].append(nombre)

        # Termina cuando hay cinco canciones favoritas.
        if len(resultados["gustan"]) >= 5:
            messagebox.showinfo(
                "¡Listo!",
                "Ya tenemos cinco canciones que te gustan."
            )
            ventana.destroy()
            return

        # Comprueba que queden otras cinco canciones sin mostrar.
        disponibles = [
            cancion for cancion in canciones
            if cancion["Cancion"] not in canciones_mostradas
        ]

        if len(disponibles) < 5:
            messagebox.showinfo(
                "Catálogo terminado",
                "No quedan cinco canciones nuevas. "
                "Se guardarán las valoraciones recogidas."
            )
            ventana.destroy()
            return

        mostrar_tanda()

    def mostrar_tanda():
        nonlocal tanda_actual, valoraciones, etiquetas_estado

        # Borra las tarjetas de la tanda anterior.
        for elemento in lista_canciones.winfo_children():
            elemento.destroy()

        # Elige cinco canciones que no se hayan mostrado antes.
        disponibles = [
            cancion for cancion in canciones
            if cancion["Cancion"] not in canciones_mostradas
        ]

        tanda_actual = random.sample(disponibles, 5)

        # Marca los títulos para evitar que se repitan.
        canciones_mostradas.update(
            cancion["Cancion"] for cancion in tanda_actual
        )

        valoraciones = {}
        etiquetas_estado = {}

        progreso.config(
            text=f"Canciones que te gustan: {len(resultados['gustan'])} de 5"
        )

        for numero, cancion in enumerate(tanda_actual, start=1):
            # Crea una tarjeta baja con una sola fila de contenido.
            tarjeta = ttk.LabelFrame(
                lista_canciones,
                text=f"Canción {numero}",
                padding=4,
                height=78
            )
            tarjeta.pack(fill="x", pady=2)
            tarjeta.pack_propagate(False)

            contenido = ttk.Frame(tarjeta)
            contenido.pack(fill="both", expand=True)

            # Muestra la portada; si falla, muestra un recuadro pequeño.
            try:
                portada = obtener_portada(cancion["Enlace"])
                imagenes.append(portada)

                ttk.Label(
                    contenido,
                    image=portada
                ).pack(side="left", padx=(0, 8))
            except Exception:
                ttk.Label(
                    contenido,
                    text="Sin portada",
                    width=10
                ).pack(side="left", padx=(0, 8))

            # Agrupa el título, artista y enlace para escuchar.
            datos_cancion = ttk.Frame(contenido)
            datos_cancion.pack(side="left", fill="x", expand=True)

            ttk.Label(
                datos_cancion,
                text=cancion["Cancion"],
                font=("Arial", 10, "bold")
            ).pack(anchor="w")

            ttk.Label(
                datos_cancion,
                text=f"Artista: {cancion['Artista']}"
            ).pack(anchor="w")

            ttk.Button(
                datos_cancion,
                text="Escuchar en Spotify",
                command=lambda url=cancion["Enlace"]: webbrowser.open(url)
            ).pack(anchor="w", pady=(2, 0))

            # Coloca el estado y los votos a la derecha.
            botones = ttk.Frame(contenido)
            botones.pack(side="right", padx=(5, 0))

            estado = ttk.Label(botones, text="Sin valorar")
            estado.pack(pady=(0, 3))
            etiquetas_estado[cancion["Cancion"]] = estado

            fila_botones = ttk.Frame(botones)
            fila_botones.pack()

            ttk.Button(
                fila_botones,
                text="Me gusta",
                command=lambda nombre=cancion["Cancion"]: valorar(nombre, True)
            ).pack(side="left", padx=2)

            ttk.Button(
                fila_botones,
                text="No me gusta",
                command=lambda nombre=cancion["Cancion"]: valorar(nombre, False)
            ).pack(side="left", padx=2)

        boton_siguiente.config(command=comprobar_tanda)
        boton_siguiente.state(["disabled"])

        # Vuelve al inicio de la lista al cargar una tanda nueva.
        lienzo.yview_moveto(0)

    # Conserva las valoraciones si el usuario cierra la ventana.
    ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)

    mostrar_tanda()
    ventana.mainloop()

    return resultados
