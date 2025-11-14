import json
import os

EQUIPOS_FILE = 'data/equipos.json'
PARTIDOS_FILE = 'data/partidos.json'

def cargar_json(ruta):
    if os.path.exists(ruta):
        with open(ruta, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def guardar_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'w', encoding='utf-8') as f:
        json.dump(datos, f, indent=4)

def inicializar_datos():
    if not os.path.exists(EQUIPOS_FILE):
        guardar_json(EQUIPOS_FILE, [])
    if not os.path.exists(PARTIDOS_FILE):
        guardar_json(PARTIDOS_FILE, [])