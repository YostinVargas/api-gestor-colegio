
import oracledb, json
import logging
from flask import Blueprint, jsonify, request, Response
from db.oracle_connection import get_oracle_connection
from db.oracle_connection import get_oracle_connection

bp_horario = Blueprint('bp_horario', __name__)


def formatear_horarios(columns, rows):
    orden_dias = ["bloque", "lunes", "martes", "miercoles", "jueves", "viernes"]
    resultado = []

    for row in rows:
        row_dict = dict(zip(columns, row))
        row_ordenado = {}

        # Agregar columnas opcionales si están disponibles
        if "id_horario" in row_dict:
            row_ordenado["id_horario"] = row_dict["id_horario"]
        if "seccion_lectiva" in row_dict:
            row_ordenado["seccion_lectiva"] = row_dict["seccion_lectiva"]

        # Agregar días en orden
        for dia in orden_dias:
            row_ordenado[dia] = row_dict.get(dia)

        resultado.append(row_ordenado)

    return resultado

@bp_horario.route('/listar-horario', methods=['GET'])
def listar_horarios():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_horario", [out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = []
        rows = []
        if result_cursor is not None:
            columns = [col[0].lower() for col in result_cursor.description]
            rows = result_cursor.fetchall()
            result_cursor.close()
        cursor.close()
        connection.close()
        if rows:
            resultado = formatear_horarios(columns, rows)
            return Response(json.dumps(resultado, ensure_ascii=False, sort_keys=False), mimetype='application/json', status=200)
        else:
            return jsonify({'message': 'No hay horarios registrados'}), 404
    except Exception as e:
        logging.exception("Unexpected error occurred")
        return jsonify({'error': 'Unexpected error', 'details': str(e)}), 500
    

@bp_horario.route('/consultar-horario/<id_horario>', methods=['GET'])
def consultar_horario(id_horario):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_horario", [id_horario, out_cursor])
        result_cursor = out_cursor.getvalue()

        columns, rows = [], []
        if result_cursor is not None:
            columns = [col[0].lower() for col in result_cursor.description]
            rows = result_cursor.fetchall()
            result_cursor.close()

        cursor.close()
        connection.close()

        if rows:
            resultado = formatear_horarios(columns, rows)
            return Response(json.dumps(resultado, ensure_ascii=False, sort_keys=False), mimetype='application/json', status=200)
        else:
            return jsonify({'message': 'Horario no encontrado'}), 404

    except Exception as e:
        logging.exception("Error en consultar_horario")
        return jsonify({'error': 'Unexpected error', 'details': str(e)}), 500



@bp_horario.route('/guardar-horario', methods=['POST'])
def guardar_horario():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_guardar_horario",
        [
            data['id_seccion_lectiva'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    

@bp_horario.route('/guardar-lecciones-horario', methods=['POST'])
def guardar_lecciones_horario():
    try:
        data = request.json
        lecciones = data.get("lecciones", [])

        connection = get_oracle_connection()
        cursor = connection.cursor()

        # Obtener tipos definidos en la BD
        tipo_leccion = connection.gettype("T_LECCION_OBJ")
        tipo_tabla_leccion = connection.gettype("T_LECCION_TAB")
        tabla_lecciones = tipo_tabla_leccion.newobject()

        # Rellenar el arreglo de objetos
        for l in lecciones:
            obj = tipo_leccion.newobject()
            obj.ID_HORARIO = l["id_horario"]
            obj.ID_BLOQUE_HORARIO = l["id_bloque_horario"]
            obj.ID_PROFESOR_MATERIA = l["id_profesor_materia"]
            obj.ID_DIVISION = l["id_division"]
            obj.ID_DIA_SEMANA = l["id_dia_semana"]
            tabla_lecciones.append(obj)

        # Variable de salida
        respuesta = cursor.var(oracledb.NUMBER)

        # Llamar procedimiento
        cursor.callproc("OPERACIONES.sp_op_guardar_lecciones_horario", [tabla_lecciones, respuesta])

        cursor.close()
        connection.close()

        return jsonify({'message': int(respuesta.getvalue())}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@bp_horario.route('/listar-bloque-horario', methods=['GET'])
def listar_bloque_horario():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_bloque_horario", [out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        rows = result_cursor.fetchall()
        result_cursor.close()
        cursor.close()
        connection.close()
        result = [dict(zip(columns, row)) for row in rows]
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500