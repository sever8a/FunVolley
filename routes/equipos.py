from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from models.database import cargar_json, guardar_json, EQUIPOS_FILE, PARTIDOS_FILE
from models.schemas import crear_equipo

equipos_bp = Blueprint('equipos', __name__)

@equipos_bp.route('/equipos', methods=['GET', 'POST'])
def equipos():
    lista_equipos = cargar_json(EQUIPOS_FILE)
    if request.method == 'POST':
        nuevo_equipo = crear_equipo(
            id=len(lista_equipos) + 1,
            nombre=request.form['nombre'],
            ciudad=request.form['ciudad'],
            categoria=request.form['categoria']
        )
        lista_equipos.append(nuevo_equipo)
        guardar_json(EQUIPOS_FILE, lista_equipos)
        return redirect(url_for('equipos.equipos'))
    return render_template('equipos.html', equipos=lista_equipos)

# ... (el resto de las rutas relacionadas con equipos)
# Editar equipo
@equipos_bp.route('/editar_equipo/<int:id>', methods=['GET', 'POST'])
def editar_equipo(id):
    equipos = cargar_json(EQUIPOS_FILE)
    equipo = next((e for e in equipos if e['id'] == id), None)
    
    if not equipo:
        return "Equipo no encontrado", 404
    
    if request.method == 'POST':
        equipo['nombre'] = request.form['nombre']
        equipo['ciudad'] = request.form['ciudad']
        equipo['categoria'] = request.form['categoria']
        guardar_json(EQUIPOS_FILE, equipos)
        return redirect(url_for('equipos'))
    
    return render_template('editar_equipo.html', equipo=equipo)

# Eliminar equipo
@equipos_bp.route('/eliminar_equipo/<int:id>', methods=['POST'])
def eliminar_equipo(id):
    equipos = cargar_json(EQUIPOS_FILE)
    partidos = cargar_json(PARTIDOS_FILE)
    
    for partido in partidos:
        if partido['local_id'] == id or partido['visitante_id'] == id:
            return jsonify({'error': 'No se puede eliminar el equipo porque está participando en partidos'}), 400
    
    equipos = [e for e in equipos if e['id'] != id]
    guardar_json(EQUIPOS_FILE, equipos)
    return redirect(url_for('equipos'))
