import oracledb
from flask import Blueprint, jsonify, request
from db.oracle_connection import get_oracle_connection

bp_division = Blueprint('bp_division', __name__)

@bp_division.route('/listar-division', methods=['GET'])
def listar_divisiones():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_division", [out_cursor])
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


@bp_division.route('/guardar-division', methods=['POST'])
def guardar_division():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_guardar_division",
        [
            data['nombre'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_division.route('/consultar-division/<id_division>', methods=['GET'])
def consultar_division(id_division):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_division", [id_division, out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        row = result_cursor.fetchone()
        result_cursor.close()
        cursor.close()
        connection.close()
        if row:
            return jsonify(dict(zip(columns, row))), 200
        else:
            return jsonify({'message': 'División no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_division.route('/actualizar-division/<id_division>', methods=['PUT'])
def actualizar_division(id_division):
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_actualizar_division",
        [
            id_division,
            data['nombre'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
