from datetime import datetime

def crear_equipo(id, nombre, ciudad, categoria):
    return {
        "id": id,
        "nombre": nombre,
        "ciudad": ciudad,
        "categoria": categoria,
        "jugadores": []
    }

def crear_jugador(id, dorsal, nombre):
    return {
        "id": id,
        "dorsal": dorsal,
        "nombre": nombre or f"Jugador {dorsal}"
    }

def crear_partido(id, local_id, visitante_id, fecha, hora, puntos_por_set=25):
    return {
        "id": id,
        "local_id": local_id,
        "visitante_id": visitante_id,
        "fecha": fecha,
        "hora": hora,
        "puntos_por_set": puntos_por_set,
        "sets_ganados_local": 0,
        "sets_ganados_visitante": 0,
        "set_actual": 1,
        "puntos_set_actual_local": 0,
        "puntos_set_actual_visitante": 0,
        "estado": "programado",
        "alineacion_local": [],
        "alineacion_visitante": [],
        "jugadores_campo_local": [],
        "jugadores_campo_visitante": [],
        "eventos": [],
        "cambios": []
    }

def crear_evento(id, tipo, equipo, jugador_id, set_actual, detalles=None):
    return {
        'id': id,
        'tipo': tipo,
        'equipo': equipo,
        'jugador_id': jugador_id,
        'set': set_actual,
        'timestamp': datetime.now().isoformat(),
        'detalles': detalles or {}
    }