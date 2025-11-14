class Modal {
    constructor(id) {
        this.modal = document.getElementById(id);
        this.overlay = document.getElementById('modal-overlay');
        this.setupEvents();
    }

    setupEvents() {
        // Cerrar cuando se haga click en el botón de cerrar
        this.modal.querySelectorAll('[data-action="close"]').forEach(button => {
            button.addEventListener('click', (e) => {
                e.preventDefault();
                e.stopPropagation();
                this.hide();
            });
        });
        
        // Cerrar cuando se haga click en el overlay (fondo oscuro)
        this.overlay.addEventListener('click', (e) => {
            if (e.target === this.overlay) {
                e.preventDefault();
                e.stopPropagation();
                this.hide();
            }
        });
        
        // Prevenir que los clicks dentro del modal cierren el overlay
        this.modal.addEventListener('click', (e) => {
            e.stopPropagation();
        });
    }

    show() {
        this.modal.classList.add('show');
        this.overlay.classList.add('show');
        document.body.style.overflow = 'hidden'; // Prevenir scroll
    }

    hide() {
        this.modal.classList.remove('show');
        this.overlay.classList.remove('show');
        document.body.style.overflow = 'auto'; // Permitir scroll
    }
}

class SeguimientoManager {
    constructor(partidoId, local, visitante) {
        this.partidoId = partidoId;
        this.local = local;
        this.visitante = visitante;
        this.socket = null;
        this.modalCambio = new Modal('modal-cambio');
        this.modalSaque = new Modal('modal-saque');
        this.init();
    }

    /* ---------- RENDER ---------- */
    renderJugadoresCampo(cont, ids, jugadores, equipo) {
        const pos = window.currentPartido[`posiciones_${equipo}`] || ids;
        const fragment = document.createDocumentFragment();
        cont.innerHTML = '';

        pos.map(id => jugadores.find(j => j.id === id))
           .filter(Boolean)
           .forEach((j, i) => {
               const div = document.createElement('div');
               div.className = 'jugador-en-campo mb-2';
               div.dataset.jugadorId = j.id;
               div.innerHTML = `
                   <div class="d-flex justify-content-between align-items-center">
                       <div>
                           <span class="badge bg-primary me-2">Pos ${i+1}</span>
                           <span class="badge bg-success">#${j.dorsal}</span>
                           <strong>${j.nombre}</strong>
                       </div>
                       <div>
                           <button class="btn btn-sm btn-outline-warning btn-cambio me-1"
                                   data-equipo="${equipo}" data-jugador="${j.id}">
                               <i class="fas fa-exchange-alt"></i>
                           </button>
                           <button class="btn btn-sm btn-outline-info btn-saque"
                                   data-equipo="${equipo}" data-jugador="${j.id}">
                               <i class="fas fa-volleyball-ball"></i>
                           </button>
                       </div>
                   </div>`;
               div.style.borderLeft = i===0 ? '4px solid #ffc107' : '3px solid #28a745';
               fragment.appendChild(div);
           });
        cont.appendChild(fragment);
    }

    renderBanquillo(cont, todos, enCampoIds, equipo) {
        const fragment = document.createDocumentFragment();
        cont.innerHTML = '';
        todos.filter(j => !enCampoIds.includes(j.id)).forEach(j => {
            const div = document.createElement('div');
            div.className = 'jugador-banquillo';
            div.dataset.jugadorId = j.id;
            div.innerHTML = `
                <span class="badge bg-secondary">#${j.dorsal}</span> ${j.nombre}
                <button class="btn btn-sm btn-outline-success btn-entrar"
                        data-equipo="${equipo}" data-jugador="${j.id}">Entrar</button>`;
            fragment.appendChild(div);
        });
        cont.appendChild(fragment);
    }

    /* ---------- UI ---------- */
    actualizarMarcador(p) {
        document.getElementById('marcador-local').textContent = p.sets_ganados_local || 0;
        document.getElementById('marcador-visitante').textContent = p.sets_ganados_visitante || 0;
        document.getElementById('puntos-set-local').textContent = p.puntos_set_actual_local || 0;
        document.getElementById('puntos-set-visitante').textContent = p.puntos_set_actual_visitante || 0;
        if (p.estado === 'finalizado') alert('¡Partido finalizado!');
    }

    actualizarJugadores(p) {
        this.renderJugadoresCampo(
            document.getElementById('jugadores-campo-local'),
            p.jugadores_campo_local,
            this.local.jugadores,
            'local'
        );
        this.renderJugadoresCampo(
            document.getElementById('jugadores-campo-visitante'),
            p.jugadores_campo_visitante,
            this.visitante.jugadores,
            'visitante'
        );
        this.renderBanquillo(
            document.getElementById('banquillo-local'),
            this.local.jugadores,
            p.jugadores_campo_local,
            'local'
        );
        this.renderBanquillo(
            document.getElementById('banquillo-visitante'),
            this.visitante.jugadores,
            p.jugadores_campo_visitante,
            'visitante'
        );
        this.posicionarJugadoresEnPista();
    }

    posicionarJugadoresEnPista() {
        const getD = s => [...document.querySelectorAll(s)].map(el => el.querySelector('.badge.bg-success')?.textContent || '');
        const dv = getD('#jugadores-campo-visitante .jugador-en-campo');
        const dl = getD('#jugadores-campo-local .jugador-en-campo');
        ['pos-1', 'pos-2', 'pos-3', 'pos-4'].forEach((c, i) => {
            const ev = document.querySelector(`.pista-visitante .${c}`);
            const el = document.querySelector(`.pista-local .${c}`);
            ev.textContent = dv[i] || '';
            ev.classList.toggle('ocupada', !!dv[i]);
            el.textContent = dl[i] || '';
            el.classList.toggle('ocupada', !!dl[i]);
        });
    }

    /* ---------- API ---------- */
    async fetchPartido() {
        const r = await fetch(`/api/partido/${this.partidoId}`);
        return r.ok ? r.json() : null;
    }

    async registrarPunto(equipo) {
        const r = await fetch(`/api/partido/${this.partidoId}/punto`, {
            method:'POST', headers:{'Content-Type':'application/json'},
            body:JSON.stringify({equipo})
        });
        if (!r.ok) throw new Error('Error registrando punto');
        const d = await r.json();
        this.actualizarTodo(d.partido);
        return d.partido;
    }

    async registrarSaque() {
        const tipo = document.getElementById('tipo-saque').value;
        const r = await fetch(`/api/partido/${this.partidoId}/saque`, {
            method:'POST', headers:{'Content-Type':'application/json'},
            body:JSON.stringify({
                equipo: this.saqueEnProceso.equipo,
                jugador_id: this.saqueEnProceso.jugadorId,
                detalles:{resultado:tipo}
            })
        });
        if (!r.ok) return alert('Error');
        const d = await r.json();
        this.modalSaque.hide();
        this.actualizarTodo(d.partido);
    }

    async realizarCambio(c) {
        const r = await fetch(`/api/partido/${this.partidoId}/cambio`, {
            method:'POST', headers:{'Content-Type':'application/json'},
            body:JSON.stringify(c)
        });
        if (!r.ok) return alert('Error');
        const d = await r.json();
        this.modalCambio.hide();
        this.actualizarTodo(d.partido);
    }

    /* ---------- MODALES ---------- */
    iniciarSaque(equipo, jugadorId) {
        const pos1 = window.currentPartido[`posiciones_${equipo}`][0];
        if (pos1 !== jugadorId) return alert('Solo Pos 1 puede sacar');
        this.saqueEnProceso = {equipo, jugadorId};
        const j = this.getJugadorById(jugadorId);
        document.getElementById('jugador-saque-nombre').textContent = `#${j.dorsal} ${j.nombre}`;
        this.modalSaque.show();
    }

    iniciarCambio(equipo, saleId) {
        this.cambio = {tipo:'cambio', equipo, jugadorSaleId:saleId};
        this.mostrarModalCambio();
    }

    iniciarEntrada(equipo, entraId) {
        this.cambio = {tipo:'entrada', equipo, jugadorEntraId:entraId};
        this.mostrarModalCambio(true);
    }

    mostrarModalCambio(isEntrada=false) {
        const m = document.getElementById('modal-cambio');
        m.querySelector('.modal-title').textContent = isEntrada ? 'Entrada' : 'Cambio';
        const jId = isEntrada ? this.cambio.jugadorEntraId : this.cambio.jugadorSaleId;
        const jugador = this.getJugadorById(jId);
        document.getElementById('jugador-sale-nombre').textContent = `#${jugador.dorsal} ${jugador.nombre}`;
        
        const sel = document.getElementById('jugador-entra-select');
        sel.innerHTML = ''; // Limpiar opciones existentes
        const opts = isEntrada ? this.getEnCampo(this.cambio.equipo) : this.getBanquillo(this.cambio.equipo);
        opts.forEach(o => {
            const option = document.createElement('option');
            option.value = o.id;
            option.textContent = `#${o.dorsal} ${o.nombre}`;
            sel.appendChild(option);
        });
        this.modalCambio.show();
    }

    getEnCampo(eq) { const k=eq==='local'?'local':'visitante'; return window.currentPartido[`jugadores_campo_${k}`].map(id=>this.getJugadorById(id)).filter(Boolean); }
    getBanquillo(eq) { const k=eq==='local'?'local':'visitante'; const todos = eq==='local'?this.local.jugadores:this.visitante.jugadores; const campo = window.currentPartido[`jugadores_campo_${k}`]; return todos.filter(j=>!campo.includes(j.id)); }
    getJugadorById(id) { return [...this.local.jugadores, ...this.visitante.jugadores].find(j=>j.id===id); }

    /* ---------- EVENTOS ---------- */
    setupEvents() {
        // Delegación de eventos en el contenedor principal
        document.getElementById('seguimiento-app').addEventListener('click', (e) => {
            const btn = e.target.closest('button');
            if (!btn) return;
            
            if (btn.classList.contains('btn-punto')) {
                e.preventDefault();
                e.stopPropagation();
                this.handlePuntoClick(btn);
            } else if (btn.classList.contains('btn-cambio')) {
                e.preventDefault();
                e.stopPropagation();
                this.iniciarCambio(btn.dataset.equipo, +btn.dataset.jugador);
            } else if (btn.classList.contains('btn-entrar')) {
                e.preventDefault();
                e.stopPropagation();
                this.iniciarEntrada(btn.dataset.equipo, +btn.dataset.jugador);
            } else if (btn.classList.contains('btn-saque')) {
                e.preventDefault();
                e.stopPropagation();
                this.iniciarSaque(btn.dataset.equipo, +btn.dataset.jugador);
            }
        });

        // Evento para confirmar cambio
        document.getElementById('confirmar-cambio').addEventListener('click', (e) => {
            e.preventDefault();
            const sel = +document.getElementById('jugador-entra-select').value;
            if (!sel) return alert('Selecciona jugador');
            const c = this.cambio.tipo === 'cambio'
                ? {equipo: this.cambio.equipo, jugador_sale: this.cambio.jugadorSaleId, jugador_entra: sel}
                : {equipo: this.cambio.equipo, jugador_sale: sel, jugador_entra: this.cambio.jugadorEntraId};
            this.realizarCambio(c);
        });

        // Evento para confirmar saque
        document.getElementById('confirmar-saque').addEventListener('click', (e) => {
            e.preventDefault();
            this.registrarSaque();
        });

        // Evento para finalizar set
        document.getElementById('btn-fin-set').addEventListener('click', () => {
            if (confirm('¿Finalizar set?')) {
                fetch(`/api/partido/${this.partidoId}/fin-set`, {method: 'POST'})
                    .then(r => r.json())
                    .then(d => this.actualizarTodo(d.partido));
            }
        });

        // Evento para finalizar partido
        document.getElementById('btn-fin-partido').addEventListener('click', () => {
            if (confirm('¿Finalizar partido?')) {
                fetch(`/api/partido/${this.partidoId}/finalizar`, {method: 'POST'})
                    .then(() => location.reload());
            }
        });
    }

    async handlePuntoClick(btn) {
        // Desactivar el botón inmediatamente para evitar dobles pulsaciones
        btn.disabled = true;
        const equipo = btn.dataset.equipo;
        try {
            await this.registrarPunto(equipo);
        } catch (err) {
            // Rehabilitar el botón en caso de error
            btn.disabled = false;
            return alert('No se pudo registrar el punto. Intenta de nuevo.');
        }

        // Tras registrar el punto: desactivar botones de +1 y permitir nuevos saques
        document.querySelectorAll('.btn-punto').forEach(b => b.disabled = true);
        document.querySelectorAll('.btn-saque').forEach(b => b.disabled = false);
        this.saqueEnProceso = null;
    }

    /* ---------- WEBSOCKET ---------- */
    connectWS() {
        const proto = location.protocol==='https:'?'wss':'ws';
        this.socket = io(`${proto}://${location.host}`, {transports:['websocket']});
        this.socket.on('connect', ()=>this.socket.emit('join_partido',{partido_id:this.partidoId}));
        this.socket.on('partido_update', d=>this.actualizarTodo(d.partido));
    }

    /* ---------- INIT ---------- */
    async init() {
        this.setupEvents();
        this.connectWS();

        // Forzar carga inicial
        const data = await this.fetchPartido();
        if (data?.partido) {
            window.currentPartido = data.partido;
            this.actualizarTodo(data.partido);  // ← Esto renderiza todo
        } else {
            alert('No se pudo cargar el partido');
        }
    }

    actualizarTodo(partido) {
        window.currentPartido = partido;

        // Renderizar desde cero
        this.renderJugadoresCampo(
            document.getElementById('jugadores-campo-local'),
            partido.jugadores_campo_local,
            this.local.jugadores,
            'local'
        );
        this.renderJugadoresCampo(
            document.getElementById('jugadores-campo-visitante'),
            partido.jugadores_campo_visitante,
            this.visitante.jugadores,
            'visitante'
        );
        this.renderBanquillo(
            document.getElementById('banquillo-local'),
            this.local.jugadores,
            partido.jugadores_campo_local,
            'local'
        );
        this.renderBanquillo(
            document.getElementById('banquillo-visitante'),
            this.visitante.jugadores,
            partido.jugadores_campo_visitante,
            'visitante'
        );

        this.actualizarMarcador(partido);
        this.posicionarJugadoresEnPista();

        // Botones
        const saqueRealizado = !!partido.saque_realizado;
        document.querySelectorAll('.btn-punto').forEach(b => b.disabled = !saqueRealizado);
        document.querySelectorAll('.btn-saque').forEach(b => b.disabled = saqueRealizado);
    }
}

/* jQuery shortcut */
const $ = s=>document.querySelector(s);
$('#puntos-set-local').textContent = $('#puntos-set-local').textContent; // fuerza init

document.addEventListener('DOMContentLoaded', ()=>{
    const app = $('#seguimiento-app');
    if (!app) return;
    const id = +app.dataset.partidoId;
    const local = window.localEquipo;
    const visitante = window.visitanteEquipo;
    window.seguimientoManager = new SeguimientoManager(id, local, visitante);
});