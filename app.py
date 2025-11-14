from flask import Flask, render_template
from models.database import inicializar_datos
from routes.equipos import equipos_bp
from routes.jugadores import jugadores_bp
from routes.partidos import partidos_bp
from routes.estadisticas import estadisticas_bp

app = Flask(__name__)

# Registrar blueprints
app.register_blueprint(equipos_bp)
app.register_blueprint(jugadores_bp)
app.register_blueprint(partidos_bp)
app.register_blueprint(estadisticas_bp)

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    inicializar_datos()
    app.run(debug=True)