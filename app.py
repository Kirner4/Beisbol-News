from flask import Flask, render_template, request, redirect
import json
from datetime import datetime
import feedparser  # <-- importamos feedparser

app = Flask(__name__)

PERSONALES = "noticias_personales.json"
AUTO = "noticias_auto.json"

# Fuentes RSS que quieres leer
RSS_FEEDS = [
    "https://www.espn.com/espn/rss/mlb/news",  # ejemplo ESPN MLB
    "https://www.mlb.com/feeds/news/rss.xml"   # ejemplo MLB oficial
]

def cargar_noticias(archivo):
    try:
        with open(archivo, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []

def guardar_noticias(archivo, datos):
    with open(archivo, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=4)

# Función para actualizar noticias automáticas desde RSS
def actualizar_noticias_auto():
    noticias = []
    for feed_url in RSS_FEEDS:
        feed = feedparser.parse(feed_url)
        for entry in feed.entries:
            noticia = {
                "titulo": entry.title,
                "contenido": entry.get("summary", ""),
                "fecha": entry.get("published", datetime.now().strftime("%Y-%m-%d"))
            }
            noticias.append(noticia)
    # Guardamos las noticias automáticas
    guardar_noticias(AUTO, noticias)

@app.route("/")
def index():
    actualizar_noticias_auto()  # Actualizamos antes de mostrar
    personales = cargar_noticias(PERSONALES)
    auto = cargar_noticias(AUTO)

    todas = personales + auto
    todas.sort(key=lambda n: n.get("fecha", ""), reverse=True)

    return render_template("index.html", noticias=todas)

@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        titulo = request.form.get("titulo")
        contenido = request.form.get("contenido")
        fecha = datetime.now().strftime("%Y-%m-%d")

        nuevas = cargar_noticias(PERSONALES)
        nuevas.append({"titulo": titulo, "contenido": contenido, "fecha": fecha})
        guardar_noticias(PERSONALES, nuevas)

        return redirect("/")
    return render_template("add.html")

if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))  # toma el puerto que Render asigna
    app.run(host="0.0.0.0", port=port, debug=True)