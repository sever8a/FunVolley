from flask import Blueprint, render_template, request, redirect, url_for, jsonify, send_file, abort
from models.database import cargar_json, guardar_json, EQUIPOS_FILE, PARTIDOS_FILE
from datetime import datetime
import io
import csv

partidos_bp = Blueprint('partidos', __name__)

@partidos_bp.route('/planificacion', methods=['GET', 'POST'])
def planificacion():
    # ... (implementación de planificación)
    equipos = cargar_json(EQUIPOS_FILE)
    partidos = cargar_json(PARTIDOS_FILE)
    if request.method == 'POST':
        local_id = int(request.form['local_id'])
        visitante_id = int(request.form['visitante_id'])
        fecha = request.form['fecha']
        hora = request.form['hora']
        if local_id != visitante_id:
            nuevo_partido = {
                "id": len(partidos) + 1,
                "local_id": local_id,
                "visitante_id": visitante_id,
                "fecha": fecha,
                "hora": hora,
                "puntos_por_set": int(request.form.get('puntos_por_set', 25)),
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
                "posiciones_local": [],      # ← NUEVO: [id_pos1, id_pos2, id_pos3, id_pos4]
                "posiciones_visitante": [],  # ← NUEVO
                "ultimo_saque_equipo": None,  # 'local' o 'visitante'
                "saque_realizado": False,     # True tras registrar saque
                "eventos": [],
                "cambios": []
            }
            partidos.append(nuevo_partido)
            guardar_json(PARTIDOS_FILE, partidos)
        return redirect(url_for('partidos.planificacion'))
    return render_template('planificacion.html', partidos=partidos, equipos=equipos)


# Seguimiento de partido
@partidos_bp.route('/seguimiento/<int:id>')
def seguimiento(id):
    partidos = cargar_json(PARTIDOS_FILE)
    equipos = cargar_json(EQUIPOS_FILE)
    
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return "Partido no encontrado", 404
    
    local = next((e for e in equipos if e['id'] == partido['local_id']), None)
    visitante = next((e for e in equipos if e['id'] == partido['visitante_id']), None)
    
    if not local or not visitante:
        return "Equipo no encontrado", 404
    
    return render_template('seguimiento.html', 
                         partido=partido, 
                         local=local, 
                         visitante=visitante)

# API para gestionar alineaciones
@partidos_bp.route('/api/partido/<int:id>/alineacion', methods=['POST'])
def actualizar_alineacion(id):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    
    data = request.get_json()
    partido['alineacion_local'] = data.get('alineacion_local', [])
    partido['alineacion_visitante'] = data.get('alineacion_visitante', [])
    partido['jugadores_campo_local'] = data.get('alineacion_local', [])
    partido['jugadores_campo_visitante'] = data.get('alineacion_visitante', [])
    
    guardar_json(PARTIDOS_FILE, partidos)
    return jsonify({'message': 'Alineación actualizada'})

@partidos_bp.route('/api/partido/<int:id>/evento', methods=['POST'])
def registrar_evento(id):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    
    data = request.get_json()
    
    # Crear el evento
    evento = {
        'id': len(partido.get('eventos', [])) + 1,
        'tipo': data['tipo'],
        'equipo': data['equipo'],
        'jugador_id': data.get('jugador_id'),
        'set': partido['set_actual'],
        'timestamp': datetime.now().isoformat(),
        'detalles': data.get('detalles', {})
    }
    
    # Actualizar marcador según el tipo de evento
    if data['tipo'] == 'punto':
        if data['equipo'] == 'local':
            partido['puntos_set_actual_local'] += 1
        else:
            partido['puntos_set_actual_visitante'] += 1
            
        # Verificar fin de set
        puntos_para_ganar = partido['puntos_por_set']
        diferencia_minima = 2
        
        local_puntos = partido['puntos_set_actual_local']
        visitante_puntos = partido['puntos_set_actual_visitante']
        
        # Verificar si algún equipo ha ganado el set
        if (local_puntos >= puntos_para_ganar or visitante_puntos >= puntos_para_ganar) and abs(local_puntos - visitante_puntos) >= diferencia_minima:
            # Fin del set
            if local_puntos > visitante_puntos:
                partido['sets_ganados_local'] += 1
            else:
                partido['sets_ganados_visitante'] += 1
            
            # Preparar siguiente set o finalizar partido
            sets_ganados_local = partido['sets_ganados_local']
            sets_ganados_visitante = partido['sets_ganados_visitante']
            
            if sets_ganados_local >= 3 or sets_ganados_visitante >= 3:
                partido['estado'] = 'finalizado'
            else:
                partido['set_actual'] += 1
                partido['puntos_set_actual_local'] = 0
                partido['puntos_set_actual_visitante'] = 0
    
    # También manejar el evento de saque
    elif data['tipo'] == 'saque':
        # Podemos registrar estadísticas del saque sin afectar el marcador
        pass
    
    if 'eventos' not in partido:
        partido['eventos'] = []
    
    partido['eventos'].append(evento)
    guardar_json(PARTIDOS_FILE, partidos)
    
    return jsonify({
        'message': 'Evento registrado',
        'partido': partido
    })

@partidos_bp.route('/api/partido/<int:id>/cambio', methods=['POST'])
def realizar_cambio(id):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    
    data = request.get_json()
    cambio = {
        'id': len(partido.get('cambios', [])) + 1,
        'equipo': data['equipo'],
        'jugador_sale': data['jugador_sale'],
        'jugador_entra': data['jugador_entra'],
        'set': partido['set_actual'],
        'timestamp': datetime.now().isoformat()  # Aquí también se usa datetime
    }
    
    # Actualizar jugadores en campo
    if data['equipo'] == 'local':
        # Remover jugador que sale
        partido['jugadores_campo_local'] = [
            j for j in partido['jugadores_campo_local'] if j != data['jugador_sale']
        ]
        # Añadir jugador que entra
        partido['jugadores_campo_local'].append(data['jugador_entra'])
    else:
        # Remover jugador que sale
        partido['jugadores_campo_visitante'] = [
            j for j in partido['jugadores_campo_visitante'] if j != data['jugador_sale']
        ]
        # Añadir jugador que entra
        partido['jugadores_campo_visitante'].append(data['jugador_entra'])
    
    if 'cambios' not in partido:
        partido['cambios'] = []
    
    partido['cambios'].append(cambio)
    guardar_json(PARTIDOS_FILE, partidos)
    
    return jsonify({'message': 'Cambio realizado', 'partido': partido})

# Finalizar partido
@partidos_bp.route('/api/partido/<int:id>/finalizar', methods=['POST'])
def finalizar_partido(id):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    
    partido['estado'] = 'finalizado'
    guardar_json(PARTIDOS_FILE, partidos)
    
    return jsonify({'message': 'Partido finalizado'})

# Descargar datos del partido
@partidos_bp.route('/descargar/<int:id>')
def descargar(id):
    partidos = cargar_json(PARTIDOS_FILE)
    equipos = cargar_json(EQUIPOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return "Partido no encontrado", 404
    
    local = next(e for e in equipos if e['id'] == partido['local_id'])
    visitante = next(e for e in equipos if e['id'] == partido['visitante_id'])
    
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(['Equipo Local', 'Equipo Visitante', 'Fecha', 'Hora', 'Sets Local', 'Sets Visitante', 'Estado'])
    writer.writerow([local['nombre'], visitante['nombre'], partido['fecha'], partido['hora'],
                     partido['sets_ganados_local'], partido['sets_ganados_visitante'], partido['estado']])
    
    # Añadir eventos
    writer.writerow([])
    writer.writerow(['Eventos del Partido'])
    writer.writerow(['Set', 'Tipo', 'Equipo', 'Jugador', 'Timestamp'])
    for evento in partido.get('eventos', []):
        jugador_nombre = "N/A"
        if evento.get('jugador_id'):
            equipo = local if evento['equipo'] == 'local' else visitante
            jugador = next((j for j in equipo.get('jugadores', []) if j['id'] == evento['jugador_id']), None)
            if jugador:
                jugador_nombre = f"{jugador['nombre']} (#{jugador['dorsal']})"
        
        writer.writerow([evento['set'], evento['tipo'], evento['equipo'], jugador_nombre, evento['timestamp']])
    
    output.seek(0)
    return send_file(io.BytesIO(output.getvalue().encode()), mimetype='text/csv', as_attachment=True,
                     download_name=f'partido_{id}.csv')

# En la ruta /partido/<id>/alineacion (POST)
@partidos_bp.route('/partido/<int:id>/alineacion', methods=['GET', 'POST'])
def gestionar_alineacion(id):
    partidos = cargar_json(PARTIDOS_FILE)
    equipos = cargar_json(EQUIPOS_FILE)
    
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return "Partido no encontrado", 404
    
    local = next((e for e in equipos if e['id'] == partido['local_id']), None)
    visitante = next((e for e in equipos if e['id'] == partido['visitante_id']), None)
    
    if request.method == 'POST':
        titulares_local = [int(x) for x in request.form.getlist('titulares_local') if x]
        titulares_visitante = [int(x) for x in request.form.getlist('titulares_visitante') if x]
        
        # Aseguramos 4 jugadores
        while len(titulares_local) < 4:
            titulares_local.append(None)
        while len(titulares_visitante) < 4:
            titulares_visitante.append(None)
        
        partido['posiciones_local'] = titulares_local[:4]
        partido['posiciones_visitante'] = titulares_visitante[:4]
        partido['jugadores_campo_local'] = titulares_local[:4]
        partido['jugadores_campo_visitante'] = titulares_visitante[:4]
        partido['estado'] = 'en_curso'
        
        guardar_json(PARTIDOS_FILE, partidos)
        broadcast_partido_update(id)
        return redirect(url_for('partidos.seguimiento', id=id))
    
    return render_template('alineacion.html', partido=partido, local=local, visitante=visitante)

# Editar partido programado
@partidos_bp.route('/partido/<int:id>/editar', methods=['GET', 'POST'])
def editar_partido(id):
    partidos = cargar_json(PARTIDOS_FILE)
    equipos = cargar_json(EQUIPOS_FILE)
    
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return "Partido no encontrado", 404
    
    # Solo se pueden editar partidos programados
    if partido['estado'] != 'programado':
        return "Solo se pueden editar partidos programados", 400
    
    if request.method == 'POST':
        partido['local_id'] = int(request.form['local_id'])
        partido['visitante_id'] = int(request.form['visitante_id'])
        partido['fecha'] = request.form['fecha']
        partido['hora'] = request.form['hora']
        partido['puntos_por_set'] = int(request.form.get('puntos_por_set', 25))
        
        guardar_json(PARTIDOS_FILE, partidos)
        return redirect(url_for('partidos.planificacion'))
    
    return render_template('editar_partido.html', 
                         partido=partido, 
                         equipos=equipos)

# Eliminar partido programado
@partidos_bp.route('/partido/<int:id>/eliminar', methods=['POST'])
def eliminar_partido(id):
    partidos = cargar_json(PARTIDOS_FILE)
    
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return "Partido no encontrado", 404
    
    # Solo se pueden eliminar partidos programados
    if partido['estado'] != 'programado':
        return jsonify({'error': 'Solo se pueden eliminar partidos programados'}), 400
    
    partidos = [p for p in partidos if p['id'] != id]
    guardar_json(PARTIDOS_FILE, partidos)
    return redirect(url_for('partidos.planificacion'))

# Añade esta ruta al archivo partidos.py
@partidos_bp.route('/api/partido/<int:id>/fin-set', methods=['POST'])
def finalizar_set(id):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    
    # Determinar ganador del set actual
    if partido['puntos_set_actual_local'] > partido['puntos_set_actual_visitante']:
        partido['sets_ganados_local'] += 1
    else:
        partido['sets_ganados_visitante'] += 1
    
    # Verificar si el partido ha finalizado
    if partido['sets_ganados_local'] >= 3 or partido['sets_ganados_visitante'] >= 3:
        partido['estado'] = 'finalizado'
    else:
        # Preparar siguiente set
        partido['set_actual'] += 1
        partido['puntos_set_actual_local'] = 0
        partido['puntos_set_actual_visitante'] = 0
    
    guardar_json(PARTIDOS_FILE, partidos)
    return jsonify({'message': 'Set finalizado', 'partido': partido})

@partidos_bp.route('/api/partido/<int:id>', methods=['GET'])
def obtener_partido(id):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    return jsonify({'partido': partido})
@partidos_bp.route('/api/partido/<int:id>/rotar/<equipo>', methods=['POST'])
def rotar_posiciones(id, equipo):
    partidos = cargar_json(PARTIDOS_FILE)
    partido = next((p for p in partidos if p['id'] == id), None)
    if not partido:
        return jsonify({'error': 'Partido no encontrado'}), 404
    
    # Rotar: Pos1 → Pos4, Pos2→Pos1, Pos3→Pos2, Pos4→Pos3
    posiciones = partido[f'posiciones_{equipo}']
    if len(posiciones) == 4:
        primer_jugador = posiciones.shift()  # Quitar Pos1
        posiciones.push(primer_jugador)      # Añadir al final
        
        # Actualizar también jugadores_campo
        partido[f'jugadores_campo_{equipo}'] = posiciones.copy()
        
        guardar_json(PARTIDOS_FILE, partidos)
        broadcast_partido_update(id)  # ← WebSocket
        return jsonify({'message': 'Posiciones rotadas', 'partido': partido})
    
    return jsonify({'error': 'No hay 4 jugadores'}), 400

# ---------- SAQUE ----------
@partidos_bp.route('/api/partido/<int:id>/saque', methods=['POST'])
def registrar_saque(id):
    partido = _get_partido(id)
    data = request.get_json()
    equipo, jid = data['equipo'], data['jugador_id']
    pos = partido[f'posiciones_{equipo}']
    if not pos or pos[0] != jid:
        return jsonify(error='Solo Pos 1 puede sacar'), 400

    partido['ultimo_saque_equipo'] = equipo
    partido['saque_realizado'] = True
    _add_evento(partido, 'saque', equipo, jid, data.get('detalles',{}))
    _save_and_broadcast(id)
    return jsonify(partido=partido)

# ---------- PUNTO ----------
@partidos_bp.route('/api/partido/<int:id>/punto', methods=['POST'])
def registrar_punto(id):
    partido = _get_partido(id)
    if not partido.get('saque_realizado'):
        return jsonify(error='Saque requerido'), 400

    eq = request.get_json()['equipo']
    partido[f'puntos_set_actual_{eq}'] += 1
    _check_fin_set(partido)

    # Rotación: equipo que **gana** el punto rota
    if eq != partido['ultimo_saque_equipo']:
        pos = partido[f'posiciones_{eq}']
        if len(pos)==4:
            pos.append(pos.pop(0))
            partido[f'jugadores_campo_{eq}'] = pos.copy()

    partido['saque_realizado'] = False
    _add_evento(partido, 'punto', eq)
    _save_and_broadcast(id)
    return jsonify(partido=partido)

# ---------- UTILIDADES ----------
def _get_partido(id):
    p = next((x for x in cargar_json(PARTIDOS_FILE) if x['id']==id), None)
    if not p: abort(404)
    return p

def _add_evento(p, tipo, eq, jid=None, det={}):
    ev = {'id':len(p.get('eventos',[]))+1, 'tipo':tipo, 'equipo':eq,
          'jugador_id':jid, 'set':p['set_actual'], 'timestamp':datetime.now().isoformat(),
          'detalles':det}
    p.setdefault('eventos', []).append(ev)

def _save_and_broadcast(id):
    guardar_json(PARTIDOS_FILE, cargar_json(PARTIDOS_FILE))
    broadcast_partido_update(id)

def broadcast_partido_update(id):
    """Placeholder for WebSocket broadcast; override with actual implementation if available.
    
    This function is intentionally a no-op so the module works even when no websocket/socketio
    integration is present. Replace or monkey-patch this function to enable real-time updates.
    """
    return

def _check_fin_set(p):
    pp = p['puntos_por_set']
    l, v = p['puntos_set_actual_local'], p['puntos_set_actual_visitante']
    if (l>=pp or v>=pp) and abs(l-v)>=2:
        p['sets_ganados_'+('local' if l>v else 'visitante')] += 1
        if p['sets_ganados_local']>=3 or p['sets_ganados_visitante']>=3:
            p['estado']='finalizado'
        else:
            p['set_actual']+=1
            p['puntos_set_actual_local']=p['puntos_set_actual_visitante']=0