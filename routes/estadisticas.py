from flask import Blueprint, render_template
from models.database import cargar_json, EQUIPOS_FILE, PARTIDOS_FILE

estadisticas_bp = Blueprint('estadisticas', __name__)

@estadisticas_bp.route('/estadisticas')
def estadisticas():
    # ... (implementación de estadísticas)
    equipos = cargar_json(EQUIPOS_FILE)
    partidos = cargar_json(PARTIDOS_FILE)
    
    # Filtrar partidos finalizados
    partidos_finalizados = [p for p in partidos if p.get('estado') == 'finalizado']
    
    ranking = []
    for equipo in equipos:
        puntos = 0
        partidos_jugados = 0
        sets_ganados = 0
        sets_perdidos = 0
        
        for partido in partidos_finalizados:
            if partido['local_id'] == equipo['id']:
                partidos_jugados += 1
                sets_ganados += partido['sets_ganados_local']
                sets_perdidos += partido['sets_ganados_visitante']
                if partido['sets_ganados_local'] > partido['sets_ganados_visitante']:
                    puntos += 3  # 3 puntos por victoria
                else:
                    puntos += 1  # 1 punto por participación
                    
            elif partido['visitante_id'] == equipo['id']:
                partidos_jugados += 1
                sets_ganados += partido['sets_ganados_visitante']
                sets_perdidos += partido['sets_ganados_local']
                if partido['sets_ganados_visitante'] > partido['sets_ganados_local']:
                    puntos += 3
                else:
                    puntos += 1
        
        ranking.append({
            "nombre": equipo['nombre'],
            "puntos": puntos,
            "partidos_jugados": partidos_jugados,
            "sets_ganados": sets_ganados,
            "sets_perdidos": sets_perdidos,
            "diferencia_sets": sets_ganados - sets_perdidos
        })
    
    ranking.sort(key=lambda x: (x['puntos'], x['diferencia_sets']), reverse=True)
    return render_template('estadisticas.html', ranking=ranking)

    pass