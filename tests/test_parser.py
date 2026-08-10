"""Tests del parser de formularios.

Estos tests validan que analizar_formulario() y generar_payload() funcionan
correctamente usando datos sinteticos (sin red).

IMPORTANTE: Todos los tests son 100% locales, no tocan Google Forms ni
requieren conexion a internet ni archivos externos.

¿Por que los datos sinteticos se generan con json.dumps() en vez de escribirlos
a mano en un string?
- La version inicial tenia brackets desbalanceados que causaban JSONDecodeError
- Con json.dumps() el JSON siempre es valido: los [ y ] estan balanceados
- Si se modifica la estructura de datos, el JSON se regenera correctamente
"""
import json

from parser_formularios import analizar_formulario, generar_payload


def _html_con_fb(data):
    """Envuelve datos Python en una pagina HTML con FB_LOAD_DATA_.

    Google Forms guarda toda la definicion del formulario en una variable
    JavaScript llamada FB_LOAD_DATA_. Para simular un formulario en tests,
    envolvemos la estructura Python en el mismo formato HTML que generaria
    Google.

    La estructura de FB_LOAD_DATA_ es:
        [None, ["descripcion", [items], "confirmacion"], "/forms", "Titulo"]

    - None: placeholder (no se usa)
    - ["descripcion", [items], "confirmacion"]: bloque principal del form
    - "/forms": ruta base
    - "Titulo": nombre del formulario

    Los items estan en data[0][1][1] — el tercer elemento del array.
    """
    return f"""<html><script>\nFB_LOAD_DATA_ = {json.dumps(data)};\n</script></html>"""


# --- DATOS SINTETICOS ---

# Formulario de 1 pagina, 3 campos: radio, escala lineal y checkboxes.
# Sin headers de seccion (tipo 8), por lo tanto total_paginas = 1.
#
# Estructura de cada item:
#   [id, pregunta, descripcion, tipo, entry_data, null*6, [null, html_pregunta]]
#
# Tipos usados:
#   2 = opcion multiple (radio)
#   4 = casillas de verificacion (checkboxes)
#   5 = escala lineal
#
# La opcion ["", None, None, None, 1] en el campo checkboxes representa
# el placeholder "Otro..." que Google Forms agrega automaticamente.
# El parser debe filtrarlo (str(opt[0]) es vacio "").
DATOS_SINGLE = _html_con_fb([
    [None, ["Encuesta simple", [
        # ---------- Radio: Color favorito ----------
        # item[3]=2 (radio), entry_id=e111111, 3 opciones
        [100, "Color favorito?", None, 2, [["e111111", [
            ["Rojo", None, None, None, 0],
            ["Azul", None, None, None, 0],
            ["Verde", None, None, None, 0],
        ], 1, None, None, None, None, None, 0]],
         None, None, None, None, None, None, [None, ""]],
        # ---------- Escala: Satisfaccion ----------
        # item[3]=5 (escala), entry_id=e222222, 5 puntos, labels [Nada, Mucho]
        [200, "Satisfaccion?", None, 5, [["e222222", [
            ["1"], ["2"], ["3"], ["4"], ["5"],
        ], 1, ["Nada", "Mucho"]]],
         None, None, None, None, None, None, [None, ""]],
        # ---------- Checkboxes: Intereses ----------
        # item[3]=4 (checkboxes), entry_id=e333333, 3 opciones + "Otro"
        # La ultima opcion ["", None, None, None, 1] es el placeholder "Otro..."
        [300, "Intereses?", None, 4, [["e333333", [
            ["Musica", None, None, None, 0],
            ["Viajes", None, None, None, 0],
            ["Deporte", None, None, None, 0],
            ["", None, None, None, 1],   # <-- placeholder "Otro" (se debe filtrar)
        ], 1, None, None, None, None, None, 0]],
         None, None, None, None, None, None, [None, ""]],
    ], ["Gracias"]], "/forms", "Test"]])


# Formulario de 2 paginas, 3 campos + 1 header de seccion.
# El item tipo 8 marca un salto de pagina:
#   - Pagina 0: Color favorito? (radio)
#   - Pagina 1: Satisfaccion? (escala) + Que te gusta? (checkboxes)
#
# pageHistory esperado: "0,1"
DATOS_MULTI = _html_con_fb([
    [None, ["Encuesta multi seccion", [
        # ---------- Pagina 0 ----------
        [100, "Color favorito?", None, 2, [["e111111", [
            ["Rojo", None, None, None, 0],
            ["Azul", None, None, None, 0],
        ], 1, None, None, None, None, None, 0]],
         None, None, None, None, None, None, [None, ""]],
        # ---------- Header de seccion (tipo 8) ----------
        # Este item NO genera campo. Solo incrementa pagina_actual.
        # item[4] = null porque no tiene entry ID ni opciones.
        [150, "SECCION 2", None, 8, None,
         None, None, None, None, None, None, [None, ""]],
        # ---------- Pagina 1 ----------
        [200, "Que tan satisfecho?", None, 5, [["e222222", [
            ["1"], ["2"], ["3"],
        ], 1, ["Poco", "Mucho"]]],
         None, None, None, None, None, None, [None, ""]],
        [300, "Que te gusta?", None, 4, [["e333333", [
            ["Musica", None, None, None, 0],
            ["Viajes", None, None, None, 0],
        ], 1, None, None, None, None, None, 0]],
         None, None, None, None, None, None, [None, ""]],
    ], ["Gracias"]], "/forms", "Test"]])


class TestAnalizarFormulario:
    """Pruebas del parser: extraccion de FB_LOAD_DATA_ y analisis de items.

    Validan que:
    - El JSON se extrae correctamente del HTML
    - Los tipos de campo (radio, checkboxes, escala) se detectan bien
    - Las opciones se extraen completas y sin el placeholder "Otro"
    - Las paginas se cuentan correctamente (headers tipo 8)
    - El page_history se genera con el formato correcto
    - Los entry IDs llevan el prefijo "entry."
    """

    def test_extrae_fb_load_data(self):
        resultado = analizar_formulario(DATOS_SINGLE)
        assert len(resultado['campos']) > 0

    def test_single_page_sin_page_history(self):
        """Form de 1 pagina: page_history debe ser solo '0'.
        total_paginas = 1 porque no hay headers tipo 8 que creen saltos."""
        resultado = analizar_formulario(DATOS_SINGLE)
        assert resultado['total_paginas'] == 1
        assert resultado['page_history'] == '0'

    def test_multi_page_con_page_history(self):
        """Form de 2 paginas: page_history debe ser '0,1'.
        El header tipo 8 entre el primer y segundo campo crea el salto."""
        resultado = analizar_formulario(DATOS_MULTI)
        assert resultado['total_paginas'] == 2
        assert resultado['page_history'] == '0,1'

    def test_cantidad_campos_single(self):
        resultado = analizar_formulario(DATOS_SINGLE)
        assert len(resultado['campos']) == 3

    def test_cantidad_campos_multi(self):
        """3 campos reales + 1 header tipo 8 = 3 campos en total.
        Los headers no cuentan como campos (no tienen entry ID)."""
        resultado = analizar_formulario(DATOS_MULTI)
        assert len(resultado['campos']) == 3

    def test_tipos_detectados(self):
        """Verifica que el parser identifica correctamente
        los codigos de tipo 2, 4 y 5 de Google Forms."""
        resultado = analizar_formulario(DATOS_SINGLE)
        tipos = {c['tipo'] for c in resultado['campos']}
        assert tipos == {'radio', 'escala', 'checkboxes'}

    def test_opciones_radio(self):
        resultado = analizar_formulario(DATOS_SINGLE)
        radio = [c for c in resultado['campos'] if c['tipo'] == 'radio'][0]
        assert radio['opciones'] == ['Rojo', 'Azul', 'Verde']

    def test_opciones_escala(self):
        """Las opciones de escala deben ser strings, no enteros.
        Google Forms espera '1', '2', etc. — no 1, 2."""
        resultado = analizar_formulario(DATOS_SINGLE)
        escala = [c for c in resultado['campos'] if c['tipo'] == 'escala'][0]
        assert escala['opciones'] == ['1', '2', '3', '4', '5']

    def test_filtro_opcion_otro(self):
        """La opcion 'Otro...' (string vacio con flag=1) NO debe aparecer
        en las opciones extraidas. El parser la filtra automaticamente."""
        resultado = analizar_formulario(DATOS_SINGLE)
        check = [c for c in resultado['campos'] if c['tipo'] == 'checkboxes'][0]
        assert 'Musica' in check['opciones']
        assert '' not in check['opciones']

    def test_scale_labels(self):
        """Las escalas lineales tienen labels en los extremos
        (ej: 'Nada' a la izquierda, 'Mucho' a la derecha)."""
        resultado = analizar_formulario(DATOS_SINGLE)
        escala = [c for c in resultado['campos'] if c['tipo'] == 'escala'][0]
        assert escala['scale_labels'] == {'min': 'Nada', 'max': 'Mucho'}

    def test_pagina_asignada_single(self):
        """En form single-page, TODOS los campos deben estar en pagina 0."""
        resultado = analizar_formulario(DATOS_SINGLE)
        for c in resultado['campos']:
            assert c['pagina'] == 0

    def test_pagina_asignada_multi(self):
        """En form multi-page:
        - Campos antes del header tipo 8 → pagina 0
        - Campos despues del header tipo 8 → pagina 1"""
        resultado = analizar_formulario(DATOS_MULTI)
        primera_pag = [c for c in resultado['campos'] if c['tipo'] == 'radio'][0]
        segunda_pag = [c for c in resultado['campos'] if c['tipo'] in ('escala', 'checkboxes')]
        assert primera_pag['pagina'] == 0
        for c in segunda_pag:
            assert c['pagina'] == 1

    def test_entry_ids_extraidos(self):
        """FB_LOAD_DATA_ guarda IDs como enteros (e111111).
        El parser los convierte a 'entry.e111111' con el prefijo."""
        resultado = analizar_formulario(DATOS_SINGLE)
        ids = {c['entry_id'] for c in resultado['campos']}
        assert ids == {'entry.e111111', 'entry.e222222', 'entry.e333333'}


class TestGenerarPayload:
    """Pruebas de generacion de payload a partir de la estructura parseada.

    Validan que:
    - El payload incluye todos los entry IDs de la estructura
    - pageHistory aparece SOLO en formularios multi-pagina
    - Los valores generados pertenecen a las opciones del campo
    - Los checkboxes tienen entre 1 y 3 elementos sin repetir
    """

    def test_incluye_todos_los_entry_ids(self):
        estructura = analizar_formulario(DATOS_SINGLE)
        payload = generar_payload(estructura)
        entry_ids_esperados = {c['entry_id'] for c in estructura['campos']}
        assert entry_ids_esperados.issubset(payload.keys())

    def test_sin_page_history_en_single(self):
        """Form single-page: el payload NO debe incluir pageHistory.
        Agregarlo en un form de 1 pagina es redundante (aunque no causa error)."""
        estructura = analizar_formulario(DATOS_SINGLE)
        payload = generar_payload(estructura)
        assert 'pageHistory' not in payload

    def test_con_page_history_en_multi(self):
        """Form multi-page: el payload DEBE incluir pageHistory.
        Sin este parametro Google solo procesa la primera pagina."""
        estructura = analizar_formulario(DATOS_MULTI)
        payload = generar_payload(estructura)
        assert payload['pageHistory'] == '0,1'

    def test_valores_en_opciones_validas(self):
        """Ejecuta 10 iteraciones para verificar que los valores aleatorios
        siempre estan dentro de las opciones disponibles del campo."""
        estructura = analizar_formulario(DATOS_SINGLE)
        for _ in range(10):
            payload = generar_payload(estructura)
            for campo in estructura['campos']:
                valor = payload[campo['entry_id']]
                if campo['tipo'] == 'checkboxes':
                    for v in valor:
                        assert v in campo['opciones']
                else:
                    assert valor in campo['opciones']

    def test_checkboxes_cantidad_1_a_3(self):
        """Ejecuta 20 iteraciones para verificar que los checkboxes
        siempre seleccionan entre 1 y 3 opciones (como maximo)."""
        estructura = analizar_formulario(DATOS_SINGLE)
        for _ in range(20):
            payload = generar_payload(estructura)
            for campo in estructura['campos']:
                if campo['tipo'] == 'checkboxes':
                    assert 1 <= len(payload[campo['entry_id']]) <= 3


if __name__ == "__main__":
    import pytest
    pytest.main([__file__, "-v"])
