from flask import Blueprint, render_template, request, redirect, url_for
from models.database import cargar_json, guardar_json, EQUIPOS_FILE

jugadores_bp = Blueprint('jugadores', __name__)

@jugadores_bp.route('/equipo/<int:id>/jugadores')
def gestionar_jugadores(id):
    equipos = cargar_json(EQUIPOS_FILE)
    equipo = next((e for e in equipos if e['id'] == id), None)
    if not equipo:
        return "Equipo no encontrado", 404
    return render_template('jugadores.html', equipo=equipo)

# ... (el resto de las rutas relacionadas con jugadores)
# Añadir jugador
@jugadores_bp.route('/equipo/<int:id>/añadir_jugador', methods=['POST'])
def añadir_jugador(id):
    equipos = cargar_json(EQUIPOS_FILE)
    equipo = next((e for e in equipos if e['id'] == id), None)
    
    if not equipo:
        return "Equipo no encontrado", 404
    
    nuevo_jugador = {
        "id": len(equipo.get('jugadores', [])) + 1,
        "dorsal": int(request.form['dorsal']),
        "nombre": request.form['nombre'] or f"Jugador {request.form['dorsal']}"
    }
    
    if 'jugadores' not in equipo:
        equipo['jugadores'] = []
    
    equipo['jugadores'].append(nuevo_jugador)
    guardar_json(EQUIPOS_FILE, equipos)
    return redirect(url_for('jugadores.gestionar_jugadores', id=id))

# Editar jugador
@jugadores_bp.route('/equipo/<int:equipo_id>/editar_jugador/<int:jugador_id>', methods=['GET', 'POST'])
def editar_jugador(equipo_id, jugador_id):
    equipos = cargar_json(EQUIPOS_FILE)
    equipo = next((e for e in equipos if e['id'] == equipo_id), None)
    
    if not equipo:
        return "Equipo no encontrado", 404
    
    jugador = next((j for j in equipo.get('jugadores', []) if j['id'] == jugador_id), None)
    
    if not jugador:
        return "Jugador no encontrado", 404
    
    if request.method == 'POST':
        jugador['dorsal'] = int(request.form['dorsal'])
        jugador['nombre'] = request.form['nombre'] or f"Jugador {request.form['dorsal']}"
        guardar_json(EQUIPOS_FILE, equipos)
        return redirect(url_for('jugadores.gestionar_jugadores', id=equipo_id))
    
    return render_template('editar_jugador.html', equipo=equipo, jugador=jugador)

# Eliminar jugador
@jugadores_bp.route('/equipo/<int:equipo_id>/eliminar_jugador/<int:jugador_id>', methods=['POST'])
def eliminar_jugador(equipo_id, jugador_id):
    equipos = cargar_json(EQUIPOS_FILE)
    equipo = next((e for e in equipos if e['id'] == equipo_id), None)
    
    if not equipo:
        return "Equipo no encontrado", 404
    
    equipo['jugadores'] = [j for j in equipo.get('jugadores', []) if j['id'] != jugador_id]
    guardar_json(EQUIPOS_FILE, equipos)
    return redirect(url_for('jugadores.gestionar_jugadores', id=equipo_id))
