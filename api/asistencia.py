
import oracledb
from flask import Blueprint, jsonify, request
from db.oracle_connection import get_oracle_connection

bp_asistencia= Blueprint('bp_asistencia', __name__)


@bp_asistencia.route('/consultar-asistencia/<id_reporte>', methods=['GET'])
def consultar_asistencia(id_reporte):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_asistencia_por_reporte", [id_reporte, out_cursor])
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


@bp_asistencia.route('/actualizar-asistencia/<id_asistencia>', methods=['PUT'])
def actualizar_asistencia(id_asistencia):
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_actualizar_asistencia",
        [
            id_asistencia,
            data['id_tipo_asistencia'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
