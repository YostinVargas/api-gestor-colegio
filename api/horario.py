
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


@bp_horario.route('/consultar-horario-por-seccion-lectiva/<id_seccion_lectiva>', methods=['GET'])
def consultar_horario_por_seccion_lectiva(id_seccion_lectiva):
    try:
        connection = get_oracle_connection()
        cursor = connection.cursor()

        out_cursor = cursor.var(oracledb.CURSOR)
        cursor.callproc(
            "OPERACIONES.sp_op_consultar_horario_por_seccion_lectiva",
            [id_seccion_lectiva, out_cursor]
        )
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
            return Response(
                json.dumps(resultado, ensure_ascii=False, sort_keys=False),
                mimetype='application/json',
                status=200
            )
        else:
            return jsonify({'message': 'Horario no encontrado'}), 404

    except Exception as e:
        logging.exception("Error en consultar_horario_por_seccion_lectiva")
        return jsonify({'error': 'Unexpected error', 'details': str(e)}), 500



@bp_horario.route('/guardar-horario', methods=['POST'])
def guardar_horario():
    try:
        data = request.json

        connection = get_oracle_connection()
        cursor = connection.cursor()

        # Parámetros OUT
        id_horario = cursor.var(oracledb.NUMBER)
        respuesta = cursor.var(oracledb.NUMBER)

        cursor.callproc(
            "OPERACIONES.sp_op_guardar_horario",
            [
                data['id_seccion_lectiva'],
                id_horario,
                respuesta
            ]
        )

        resultado_id_horario = id_horario.getvalue()
        resultado_respuesta = respuesta.getvalue()

        cursor.close()
        connection.close()

        return jsonify({
            'id_horario': int(resultado_id_horario) if resultado_id_horario is not None else None,
            'respuesta': int(resultado_respuesta) if resultado_respuesta is not None else None
        }), 201

    except Exception as e:
        return jsonify({'error': str(e)}), 500

@bp_horario.route('/guardar-lecciones-horario', methods=['POST'])
def guardar_lecciones_horario():
    try:
        data = request.json
        lecciones = data.get("lecciones", [])

        connection = get_oracle_connection()
        cursor = connection.cursor()

        # Tipos Oracle
        tipo_leccion = connection.gettype("T_LECCION_OBJ")
        tipo_tabla_leccion = connection.gettype("T_LECCION_TAB")
        tipo_tabla_conflicto = connection.gettype("T_CONFLICTO_TAB")

        # Crear colección de lecciones
        tabla_lecciones = tipo_tabla_leccion.newobject()

        for l in lecciones:
            obj = tipo_leccion.newobject()

            obj.ID_HORARIO = l["id_horario"]
            obj.ID_BLOQUE_HORARIO = l["id_bloque_horario"]
            obj.ID_PROFESOR_MATERIA = l["id_profesor_materia"]
            obj.ID_DIVISION = l["id_division"]
            obj.ID_DIA_SEMANA = l["id_dia_semana"]

            tabla_lecciones.append(obj)

        # Parámetros OUT
        conflictos = cursor.var(oracledb.OBJECT, typename="T_CONFLICTO_TAB")
        respuesta = cursor.var(oracledb.NUMBER)

        # Llamar procedimiento
        cursor.callproc(
            "OPERACIONES.sp_op_guardar_lecciones_horario",
            [
                tabla_lecciones,
                conflictos,
                respuesta
            ]
        )

        resultado_conflictos = conflictos.getvalue()
        resultado_respuesta = respuesta.getvalue()

        # Convertir conflictos Oracle a lista Python
        lista_conflictos = []

        if resultado_conflictos is not None:
            lista_conflictos = [
                int(conflicto)
                for conflicto in resultado_conflictos.aslist()
            ]

        cursor.close()
        connection.close()

        return jsonify({
            "conflictos": lista_conflictos,
            "respuesta": int(resultado_respuesta)
                if resultado_respuesta is not None else None
        }), 201

    except Exception as e:
        return jsonify({
            "error": str(e)
        }), 500

    
    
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