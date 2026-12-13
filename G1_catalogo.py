#Javi
import csv
path = r" # lugar donde se pega el path del archivo tracks. ej : C:\Users\juanm\Downloads\tracks.csv"

def construirCatalogoDesdeCsv(nombre_archivo_csv):    # Función que lee el CSV y devuelve el diccionario 'catalogo'
    diccionario_catalogo = {}                                      # Diccionario final donde se guardarán todas las canciones

    with open(nombre_archivo_csv, mode="r", encoding="utf-8") as archivo_csv_spotify:   # Abre 'tracks.csv' permitiendo tildes y eñes
        lector_filas_csv = csv.DictReader(archivo_csv_spotify)                          # Lee cada fila del CSV usando los nombres de sus columnas

        for fila_cancion_csv in lector_filas_csv:                  # Recorre una a una cada canción (fila) del archivo CSV
            # 1. Datos básicos extraídos de las columnas 'track_name' y 'artist_name' del CSV
            nombre_cancion_csv = fila_cancion_csv.get("track_name", "").strip() or "Sin titulo"
            nombre_artista_csv = fila_cancion_csv.get("artist_name", "").strip() or "Desconocido"

            # 2. Clave principal para el diccionario 'catalogo' (si hay dos canciones con el mismo nombre, añade el artista)
            clave_unica_catalogo = nombre_cancion_csv
            if clave_unica_catalogo in diccionario_catalogo:
                clave_unica_catalogo = f"{nombre_cancion_csv} ({nombre_artista_csv})"

            # 3. Textos extraídos de las columnas de género, álbum y tonalidad del CSV
            genero_principal_csv = fila_cancion_csv.get("artist_main_genre", "").strip() or "Desconocido"
            nombre_album_csv = fila_cancion_csv.get("album_name", "").strip() or "Desconocido"
            tonalidad_musical_csv = fila_cancion_csv.get("key_name", "").strip() or "Desconocida"

            # 4. Valores numéricos en formato texto extraídos del CSV (pueden venir vacíos)
            anio_lanzamiento_csv = fila_cancion_csv.get("release_year", "").strip()
            popularidad_spotify_csv = fila_cancion_csv.get("popularity", "").strip()
            duracion_minutos_csv = fila_cancion_csv.get("duration_min", "").strip()
            tempo_bpm_csv = fila_cancion_csv.get("tempo", "").strip()
            volumen_db_csv = fila_cancion_csv.get("loudness_db", "").strip()

            # 5. Conversión de los textos del CSV a números reales (int o float) para usarlos en el recomendador
            anio_lanzamiento_num = int(float(anio_lanzamiento_csv)) if anio_lanzamiento_csv else None
            popularidad_spotify_num = int(float(popularidad_spotify_csv)) if popularidad_spotify_csv else None
            duracion_minutos_num = float(duracion_minutos_csv) if duracion_minutos_csv else None
            tempo_bpm_num = float(tempo_bpm_csv) if tempo_bpm_csv else None
            volumen_db_num = float(volumen_db_csv) if volumen_db_csv else None

            # 6. Guardamos la canción en 'diccionario_catalogo' con las claves acordadas por el grupo
            diccionario_catalogo[clave_unica_catalogo] = {
                "Genero": genero_principal_csv,
                "Artista": nombre_artista_csv,
                "Album": nombre_album_csv,
                "Anio": anio_lanzamiento_num,
                "Popularidad": popularidad_spotify_num,
                "Duracion_min": duracion_minutos_num,
                "BPM": tempo_bpm_num,
                "Tonalidad": tonalidad_musical_csv,
                "Volumen_dB": volumen_db_num,
                "Enlace": fila_cancion_csv.get("track_url","").strip()
            }

    return diccionario_catalogo


catalogo = construirCatalogoDesdeCsv(path)    # Variable global lista para que el resto del grupo haga: from catalogo import catalogo

if __name__ == "__main__":                # Bloque de prueba: solo se ejecuta si lanzas este archivo directamente
    print("Total de canciones cargadas en catalogo:", len(catalogo))
    for nombre_cancion in list(catalogo)[:3]:
        print(nombre_cancion, "->", catalogo[nombre_cancion])
