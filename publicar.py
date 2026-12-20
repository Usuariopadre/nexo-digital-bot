import os
import json
import random
import urllib.request
from publicaciones import PUBLICACIONES

TOKEN = os.environ["BOT_TOKEN"]
CANAL = "@NexoDigitalES"

ARCHIVO_HISTORIAL = "publicaciones_usadas.json"


def cargar_historial():
    try:
        with open(ARCHIVO_HISTORIAL, "r", encoding="utf-8") as archivo:
            return json.load(archivo)
    except FileNotFoundError:
        return []


def guardar_historial(usadas):
    with open(ARCHIVO_HISTORIAL, "w", encoding="utf-8") as archivo:
        json.dump(usadas, archivo, ensure_ascii=False, indent=4)


def publicar():
    usadas = cargar_historial()

    disponibles = [
        p for p in PUBLICACIONES
        if p["id"] not in usadas
    ]

    if not disponibles:
        usadas = []
        disponibles = PUBLICACIONES.copy()

    publicacion = random.choice(disponibles)

    datos = {
        "chat_id": CANAL,
        "text": publicacion["texto"]
    }

    url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    solicitud = urllib.request.Request(
        url,
        data=json.dumps(datos).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(solicitud) as respuesta:
        resultado = json.loads(respuesta.read().decode("utf-8"))

    if resultado.get("ok"):
        usadas.append(publicacion["id"])
        guardar_historial(usadas)
        print(f"Publicación {publicacion['id']} enviada correctamente.")
    else:
        raise Exception("Telegram no pudo enviar la publicación.")


if __name__ == "__main__":
    publicar()
