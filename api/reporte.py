from datetime import datetime
import oracledb
from flask import Blueprint, jsonify, request
from db.oracle_connection import get_oracle_connection

bp_reporte = Blueprint('bp_reporte', __name__)

@bp_reporte.route('/listar-reporte', methods=['GET'])
def listar_reportes():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_reporte", [out_cursor])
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

@bp_reporte.route('/consultar-reporte/<id_reporte>', methods=['GET'])
def consultar_reporte(id_reporte):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_reporte", [id_reporte, out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        row = result_cursor.fetchone()
        result_cursor.close()
        cursor.close()
        connection.close()
        if row:
            return jsonify(dict(zip(columns, row))), 200
        else:
            return jsonify({'message': 'Reporte no encontrado'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_reporte.route('/guardar-reporte', methods=['POST'])
def guardar_reporte():
    try:
        data = request.json
        asistencias = data.get("asistencias", [])

        connection = get_oracle_connection()
        cursor = connection.cursor()

        # Obtener tipos definidos en Oracle
        tipo_asistencia_obj = connection.gettype("T_ASISTENCIA_OBJ")
        tipo_asistencias_tabla = connection.gettype("T_ASISTENCIA_TAB")

        # Crear colección de asistencias
        lote_asistencias = tipo_asistencias_tabla.newobject()

        for asistencia in asistencias:
            obj = tipo_asistencia_obj.newobject()
            obj.ID_ESTUDIANTE_SECCION = asistencia['id_estudiante_seccion']
            obj.ID_TIPO_ASISTENCIA = asistencia['id_tipo_asistencia']
            lote_asistencias.append(obj)

        # Variable OUT para resultado
        respuesta_out = cursor.var(oracledb.NUMBER)

        # Llamar al procedimiento con id_leccion
        cursor.callproc("OPERACIONES.sp_op_guardar_reporte", [
            data['id_leccion'],  
            datetime.strptime(data['fecha'], '%Y-%m-%d').date(),
            lote_asistencias,
            respuesta_out
        ])

        connection.commit()
        cursor.close()
        connection.close()

        return jsonify({'respuesta': int(respuesta_out.getvalue())}), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500    

@bp_reporte.route('/actualizar-reporte/<id_reporte>', methods=['PUT'])
def actualizar_reporte(id_reporte):
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_actualizar_reporte",
        [
            id_reporte,
            data['id_leccion'],
            datetime.strptime(data['fecha'], '%Y-%m-%d').date(),
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
