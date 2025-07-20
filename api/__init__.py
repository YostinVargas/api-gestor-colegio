from .estudiante import bp_estudiante
from .profesor import bp_profesor
from .seccion import bp_seccion
from .division import bp_division
from .materia import bp_materia
from .tipo_asistencia import bp_tipo_asistencia
from .reporte import bp_reporte
from .horario import bp_horario
from .asistencia import bp_asistencia

def register_routes(app):
    app.register_blueprint(bp_estudiante, url_prefix='/api/estudiante')
    app.register_blueprint(bp_profesor, url_prefix='/api/profesor')
    app.register_blueprint(bp_seccion, url_prefix='/api/seccion')
    app.register_blueprint(bp_division, url_prefix='/api/division')
    app.register_blueprint(bp_horario, url_prefix='/api/horario')
    app.register_blueprint(bp_materia, url_prefix='/api/materia')
    app.register_blueprint(bp_tipo_asistencia, url_prefix='/api/tipo-asistencia')
    app.register_blueprint(bp_reporte, url_prefix='/api/reporte')
    app.register_blueprint(bp_asistencia, url_prefix='/api/asistencia')
    # You can register other blueprints here as needed
    # e.g., app.register_blueprint(bp_asistencia, url_prefix='/api/asistencia')