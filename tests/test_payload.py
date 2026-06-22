import form_automatizador


class TestGenerarPayload:

    def test_tiene_todas_las_llaves(self):
        payload = form_automatizador.generar_payload()
        llaves_esperadas = {
            form_automatizador.ENTRY_ID_EDAD,
            form_automatizador.ENTRY_ID_COLOR,
            form_automatizador.ENTRY_ID_FRECUENCIA,
            form_automatizador.ENTRY_ID_SATISFACCION,
            form_automatizador.ENTRY_ID_INTERESES,
            form_automatizador.ENTRY_ID_CONTACTO,
            form_automatizador.ENTRY_ID_RECOMENDACION,
            form_automatizador.ENTRY_ID_COMENTARIO,
        }
        assert set(payload.keys()) == llaves_esperadas

    def test_valor_edad_en_opciones(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert payload[form_automatizador.ENTRY_ID_EDAD] in form_automatizador.OPCIONES_EDAD

    def test_valor_color_en_opciones(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert payload[form_automatizador.ENTRY_ID_COLOR] in form_automatizador.OPCIONES_COLOR

    def test_valor_frecuencia_en_opciones(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert payload[form_automatizador.ENTRY_ID_FRECUENCIA] in form_automatizador.OPCIONES_FRECUENCIA

    def test_valor_satisfaccion_en_escala(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert payload[form_automatizador.ENTRY_ID_SATISFACCION] in form_automatizador.ESCALA_1_5

    def test_valor_contacto_en_opciones(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert payload[form_automatizador.ENTRY_ID_CONTACTO] in form_automatizador.OPCIONES_CONTACTO

    def test_valor_recomendacion_en_opciones(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert payload[form_automatizador.ENTRY_ID_RECOMENDACION] in form_automatizador.OPCIONES_RECOMENDACION

    def test_intereses_cantidad_valida(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            intereses = payload[form_automatizador.ENTRY_ID_INTERESES]
            assert 1 <= len(intereses) <= 3

    def test_intereses_en_pool(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            intereses = payload[form_automatizador.ENTRY_ID_INTERESES]
            for interes in intereses:
                assert interes in form_automatizador.POOL_INTERESES

    def test_intereses_sin_duplicados(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            intereses = payload[form_automatizador.ENTRY_ID_INTERESES]
            assert len(intereses) == len(set(intereses))

    def test_comentario_no_vacio(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert len(payload[form_automatizador.ENTRY_ID_COMENTARIO]) > 0

    def test_comentario_menor_o_igual_100(self):
        for _ in range(20):
            payload = form_automatizador.generar_payload()
            assert len(payload[form_automatizador.ENTRY_ID_COMENTARIO]) <= 100

    def test_tipo_datos_correctos(self):
        for _ in range(10):
            payload = form_automatizador.generar_payload()
            assert isinstance(payload[form_automatizador.ENTRY_ID_EDAD], str)
            assert isinstance(payload[form_automatizador.ENTRY_ID_COLOR], str)
            assert isinstance(payload[form_automatizador.ENTRY_ID_SATISFACCION], str)
            assert isinstance(payload[form_automatizador.ENTRY_ID_INTERESES], list)
            assert isinstance(payload[form_automatizador.ENTRY_ID_COMENTARIO], str)
