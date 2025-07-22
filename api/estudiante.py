import oracledb
from flask import Blueprint, jsonify, request
from db.oracle_connection import get_oracle_connection

bp_estudiante = Blueprint('bp_estudiante', __name__)

@bp_estudiante.route('/listar-estudiante', methods=['GET'])
def listar_estudiantes():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_estudiante", [out_cursor])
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

@bp_estudiante.route('/listar-estudiante-por-seccion-lectiva/<id_seccion_lectiva>', methods=['GET'])
def listar_estudiantes_por_seccion_lectiva(id_seccion_lectiva):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_estudiante_por_seccion_lectiva", [id_seccion_lectiva, out_cursor])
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

@bp_estudiante.route('/guardar-estudiante', methods=['POST'])
def guardar_estudiante():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()

        response = cursor.var(int)
        
        cursor.callproc("OPERACIONES.sp_op_guardar_estudiante",
        [
        data['identificacion'],
        data['nombre'],
        data['apellido'],
        data['correo'],
        data['telefono'],
        data['estado'],
        response
        ])

        cursor.close()
        connection.close()

        return jsonify({'message': response.getvalue()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_estudiante.route('/consultar-estudiante/<identificacion>', methods=['GET'])
def consultar_estudiante(identificacion):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_estudiante", [identificacion, out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        row = result_cursor.fetchone()
        result_cursor.close()
        cursor.close()
        connection.close()
        if row:
            return jsonify(dict(zip(columns, row))), 200
        else:
            return jsonify({'message': 'Estudiante no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@bp_estudiante.route('/actualizar-estudiante/<id_estudiante>', methods=['PUT'])
def actualizar_estudiante(id_estudiante):
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_actualizar_estudiante",
        [
            id_estudiante,
            data['identificacion'],
            data['nombre'],
            data['apellido'],
            data['correo'],
            data['telefono'],
            data['estado'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
@bp_estudiante.route('/asignar-seccion', methods=['POST'])
def asignar_seccion_lectiva():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        
        cursor.callproc("OPERACIONES.sp_op_actualizar_estudiante_seccion",
        [
            data['id_estudiante'],
            data['id_division'],
            data['id_seccion_lectiva'],
            response
        ])

        print(data['id_estudiante'], data['id_division'], data['id_seccion_lectiva'])
        print("res:" + str(response.getvalue()))

        cursor.close()
        connection.close()
        
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    