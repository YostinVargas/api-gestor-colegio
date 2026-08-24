from flask import request
import oracledb
from flask import Blueprint, jsonify
from db.oracle_connection import get_oracle_connection

bp_profesor = Blueprint('bp_profesor', __name__)

@bp_profesor.route('/listar-profesor', methods=['GET'])
def listar_profesores():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_profesor", [out_cursor])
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

@bp_profesor.route('/consultar-profesor-por-materia/<id_materia>', methods=['GET'])
def consultar_profesores_por_materia(id_materia):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_profesor_por_materia", [id_materia, out_cursor])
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
    
@bp_profesor.route('/consultar-profesor/<identificacion>', methods=['GET'])
def consultar_profesor(identificacion):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_profesor", [identificacion, out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        row = result_cursor.fetchone()
        result_cursor.close()
        cursor.close()
        connection.close()
        if row:
            return jsonify(dict(zip(columns, row))), 200
        else:
            return jsonify({'message': 'Profesor no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_profesor.route('/guardar-profesor', methods=['POST'])
def guardar_profesor():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_guardar_profesor",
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

@bp_profesor.route('/actualizar-profesor/<id_profesor>', methods=['PUT'])
def actualizar_profesor(id_profesor):
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_actualizar_profesor",
        [
            id_profesor,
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
    
@bp_profesor.route('/asignar-materia', methods=['POST'])
def asignar_materia_lectiva():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        
        cursor.callproc("OPERACIONES.sp_op_actualizar_profesor_materia",
        [
            data['id_profesor'],
            data['id_materia'],
            response
        ])

        cursor.close()
        connection.close()
        
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
