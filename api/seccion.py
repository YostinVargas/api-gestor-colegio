import oracledb
from flask import Blueprint, jsonify, request
from db.oracle_connection import get_oracle_connection

bp_seccion = Blueprint('bp_seccion', __name__)

@bp_seccion.route('/listar-seccion', methods=['GET'])
def listar_secciones():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_seccion", [out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        rows = result_cursor.fetchall()
        if result_cursor is not None:
            result_cursor.close()
        cursor.close()
        connection.close()
        result = [dict(zip(columns, row)) for row in rows]
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp_seccion.route('/listar-seccion-lectiva', methods=['GET'])
def listar_seccion_lectiva():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        out_cursor = cursor.var(oracledb.CURSOR)
        
        # Llama al procedimiento almacenado
        cursor.callproc("OPERACIONES.sp_op_listar_seccion_lectiva", [out_cursor])
        
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        rows = result_cursor.fetchall()

        # Cierre de cursores y conexión
        if result_cursor is not None:
            result_cursor.close()
        cursor.close()
        connection.close()

        # Transformación de resultado a lista de diccionarios
        result = [dict(zip(columns, row)) for row in rows]
        return jsonify(result), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_seccion.route('/consultar-seccion/<id_seccion>', methods=['GET'])
def consultar_seccion(id_seccion):
    try:
        
        connection = get_oracle_connection()
        
        cursor = connection.cursor()
       
        out_cursor = cursor.var(oracledb.CURSOR)
      
        cursor.callproc("OPERACIONES.sp_op_consultar_seccion", [id_seccion, out_cursor])
        result_cursor = out_cursor.getvalue()
       
        if result_cursor is not None:
            columns = [col[0].lower() for col in result_cursor.description]
           
            row = result_cursor.fetchone()
            
            result_cursor.close()
        else:
           
            columns = []
            row = None
        cursor.close()
        
        connection.close()
        
        if row:
           
            return jsonify(dict(zip(columns, row))), 200
        else:
            
            return jsonify({'message': 'Sección no encontrada'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_seccion.route('/guardar-seccion', methods=['POST'])
def guardar_seccion():
    try:
        data = request.json
        connection = get_oracle_connection()
        cursor = connection.cursor()
        response = cursor.var(int)
        cursor.callproc("OPERACIONES.sp_op_guardar_seccion",
        [
            data['id_numero_seccion'],
            data['id_grado'],
            response
        ])
        cursor.close()
        connection.close()
        return jsonify({'message': response.getvalue()}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_seccion.route('/guardar-secciones-lectivas', methods=['POST'])
def guardar_secciones_lectivas():
    try:
        data = request.json
        anio = int(data["anio"])
        id_secciones = data["secciones"]

        connection = get_oracle_connection()
        cursor = connection.cursor()

        # Crear arreglo tipo Oracle
        tipo_tabla = connection.gettype("T_ID_SECCION_TAB")
        arreglo_secciones = tipo_tabla.newobject()
        arreglo_secciones.extend([int(s) for s in id_secciones])

        respuesta = cursor.var(int)

        cursor.callproc("OPERACIONES.sp_op_guardar_secciones_lectivas", [
            anio,
            arreglo_secciones,
            respuesta
        ])

        cursor.close()
        connection.close()

        return jsonify({"message": "Secciones asignadas", "codigo": respuesta.getvalue()}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500

 
@bp_seccion.route('/listar-numero-seccion', methods=['GET'])
def listar_numero_seccion():
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_listar_numero_seccion", [out_cursor])
        result_cursor = out_cursor.getvalue()
        columns = [col[0].lower() for col in result_cursor.description]
        rows = result_cursor.fetchall()
        if result_cursor is not None:
            result_cursor.close()
        cursor.close()
        connection.close()
        result = [dict(zip(columns, row)) for row in rows]
        return jsonify(result), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_seccion.route('/consultar-divisiones-seccion-lectiva/<id_seccion_lectiva>', methods=['GET'])
def consultar_divisiones_seccion_lectiva(id_seccion_lectiva):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()
        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc("OPERACIONES.sp_op_consultar_divisiones_seccion_lectiva", [id_seccion_lectiva, out_cursor])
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
