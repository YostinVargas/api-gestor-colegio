import oracledb
from flask import Blueprint, jsonify, request
from db.oracle_connection import get_oracle_connection

bp_materia = Blueprint('bp_materia', __name__)

@bp_materia.route('/listar-materia', methods=['GET'])
def listar_materias():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_materia", [out_cursor])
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

@bp_materia.route('/guardar-materia', methods=['POST'])
def guardar_materia():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_guardar_materia",
        [
            data['nombre'],
            data['descripcion'],
            data['estado'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_materia.route('/consultar-materia/<id_materia>', methods=['GET'])
def consultar_materia(id_materia):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_materia", [id_materia, out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        row = result_cursor.fetchone()
        result_cursor.close()
        cursor.close()
        connection.close()
        if row:
            return jsonify(dict(zip(columns, row))), 200
        else:
            return jsonify({'message': 'Materia no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_materia.route('/actualizar-materia/<id_materia>', methods=['PUT'])
def actualizar_materia(id_materia):
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_actualizar_materia",
        [
            id_materia,
            data['nombre'],
            data['descripcion'],
            data['estado'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
