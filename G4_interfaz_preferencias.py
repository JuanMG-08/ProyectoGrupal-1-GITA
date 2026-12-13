#Jairo

import json #carga herramientas para leer JSON que devuelve Spotify al consultar una portada
import random
import tkinter as tk
import urllib.request
import urllib.parse
import webbrowser
from io import BytesIO
from tkinter import ttk, messagebox #tk genera ventanas, ttk controles con un aspecto más actual, messagebox sirve para mostrar avisos
from PIL import Image, ImageTk #biblioteca que procesa imágenes en tkinter
def CrearPreferencias(datos): #funcion de la interfaz
    canciones = []
    for nombre, informacion in datos.items(): #recorre el catálogo, nombre es la clave de la canción, información es el diccionario
        enlace = informacion.get("Enlace", "").strip()
        if enlace:
            canciones.append({
                "Cancion": nombre,
                "Artista": informacion.get("Artista", "Desconocido"),
                "Enlace": enlace})
    resultados = {"gustan": [],"no_gustan": []}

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
    ventana.geometry("850x740")
    ventana.minsize(760, 650)
    ventana.resizable(True, True)

    panel = ttk.Frame(ventana, padding=10)
    panel.pack(fill="both", expand=True)

    ttk.Label(panel, text="Descubre tu música",font=("Arial", 16, "bold")).pack(anchor="w")
    ttk.Label(panel, text="Escucha cada canción y dinos si te gusta.").pack(anchor="w", pady=(2, 5))

    progreso = ttk.Label(panel, text="")
    progreso.pack(anchor="w", pady=(0, 6))

    # Área desplazable para las tarjetas.
    contenedor_lista = ttk.Frame(panel)
    contenedor_lista.pack(fill="both", expand=True)

    lienzo = tk.Canvas(contenedor_lista, highlightthickness=0)
    barra_desplazamiento = ttk.Scrollbar(contenedor_lista,orient="vertical",command=lienzo.yview)
    lienzo.configure(yscrollcommand=barra_desplazamiento.set)

    barra_desplazamiento.pack(side="right", fill="y")
    lienzo.pack(side="left", fill="both", expand=True)

    lista_canciones = ttk.Frame(lienzo)
    ventana_lista = lienzo.create_window((0, 0),
        window=lista_canciones,anchor="nw")

    def actualizar_area_desplazable(event=None):
        lienzo.configure(scrollregion=lienzo.bbox("all"))

    def ajustar_ancho_tarjetas(event):
        lienzo.itemconfigure(ventana_lista, width=event.width)
        
    lista_canciones.bind("<Configure>", actualizar_area_desplazable)
    lienzo.bind("<Configure>", ajustar_ancho_tarjetas)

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
    boton_siguiente.pack(anchor="e", pady=(6, 0))
    boton_siguiente.state(["disabled"])

    def obtener_portada(enlace_spotify):
        url_oembed = ("https://open.spotify.com/oembed?url=" + urllib.parse.quote(enlace_spotify, safe=""))
        solicitud = urllib.request.Request( url_oembed,headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(solicitud, timeout=5) as respuesta:
            datos_oembed = json.loads(respuesta.read().decode("utf-8"))
        solicitud_imagen = urllib.request.Request(datos_oembed["thumbnail_url"],headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(solicitud_imagen, timeout=5) as respuesta:
            imagen = Image.open(BytesIO(respuesta.read()))
        imagen.thumbnail((70, 70))
        return ImageTk.PhotoImage(imagen)

    def valorar(nombre_cancion, gusta):
        valoraciones[nombre_cancion] = gusta
        etiquetas_estado[nombre_cancion].config(text="Te gusta" if gusta else "No te gusta")
        if len(valoraciones) == len(tanda_actual):
            boton_siguiente.state(["!disabled"])

    def comprobar_tanda():
        for cancion in tanda_actual:
            nombre = cancion["Cancion"]
            if valoraciones[nombre]:
                resultados["gustan"].append(nombre)
            else:
                resultados["no_gustan"].append(nombre)
        if len(resultados["gustan"]) >= 5:
            messagebox.showinfo("¡Listo!","Ya tenemos cinco canciones que te gustan.")
            ventana.destroy()
            return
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
        for elemento in lista_canciones.winfo_children():
            elemento.destroy()
        disponibles = [
            cancion for cancion in canciones
            if cancion["Cancion"] not in canciones_mostradas]

        tanda_actual = random.sample(disponibles, 5)
        canciones_mostradas.update(cancion["Cancion"] for cancion in tanda_actual)
        valoraciones = {}
        etiquetas_estado = {}
        progreso.config(text=f"Canciones que te gustan: {len(resultados['gustan'])} de 5")
        for numero, cancion in enumerate(tanda_actual, start=1):
            # Tarjeta más alta para que quepan todos sus controles.
            tarjeta = ttk.LabelFrame( lista_canciones,text=f"Canción {numero}",padding=6,height=118)
            tarjeta.pack(fill="x", pady=4)
            tarjeta.pack_propagate(False)

            contenido = ttk.Frame(tarjeta)
            contenido.pack(fill="both", expand=True)
            try:
                portada = obtener_portada(cancion["Enlace"])
                imagenes.append(portada)

                ttk.Label(contenido,image=portada).pack(side="left", padx=(0, 10))
            except Exception:
                ttk.Label(contenido,text="Portada no disponible",width=18).pack(side="left", padx=(0, 10))
            datos_cancion = ttk.Frame(contenido)
            datos_cancion.pack(side="left", fill="both", expand=True)

            ttk.Label(datos_cancion,text=cancion["Cancion"],font=("Arial", 11, "bold"),wraplength=390).pack(anchor="w")
            ttk.Label(datos_cancion, text=f"Artista: {cancion['Artista']}",wraplength=390).pack(anchor="w", pady=(2, 4))
            ttk.Button(datos_cancion,text="Escuchar en Spotify",command=lambda url=cancion["Enlace"]: webbrowser.open(url)).pack(anchor="w")

            botones = ttk.Frame(contenido)
            botones.pack(side="right", padx=(8, 0))

            estado = ttk.Label(botones, text="Sin valorar")
            estado.pack(pady=(0, 5))
            etiquetas_estado[cancion["Cancion"]] = estado

            ttk.Button(botones,text="Me gusta",command=lambda nombre=cancion["Cancion"]: valorar(nombre, True)).pack(fill="x", pady=2)
            ttk.Button(botones,text="No me gusta",command=lambda nombre=cancion["Cancion"]: valorar(nombre, False)).pack(fill="x", pady=2)

        boton_siguiente.config(command=comprobar_tanda)
        boton_siguiente.state(["disabled"])
        lienzo.yview_moveto(0)
    ventana.protocol("WM_DELETE_WINDOW", ventana.destroy)
    mostrar_tanda()
    ventana.mainloop()

    return resultados
