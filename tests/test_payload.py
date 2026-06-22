import inyector


class TestGenerarPayload:

    def test_tiene_todas_las_llaves(self):
        payload = inyector.generar_payload()
        llaves_esperadas = {
            inyector.ENTRY_ID_EDAD,
            inyector.ENTRY_ID_COLOR,
            inyector.ENTRY_ID_FRECUENCIA,
            inyector.ENTRY_ID_SATISFACCION,
            inyector.ENTRY_ID_INTERESES,
            inyector.ENTRY_ID_CONTACTO,
            inyector.ENTRY_ID_RECOMENDACION,
            inyector.ENTRY_ID_COMENTARIO,
        }
        assert set(payload.keys()) == llaves_esperadas

    def test_valor_edad_en_opciones(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert payload[inyector.ENTRY_ID_EDAD] in inyector.OPCIONES_EDAD

    def test_valor_color_en_opciones(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert payload[inyector.ENTRY_ID_COLOR] in inyector.OPCIONES_COLOR

    def test_valor_frecuencia_en_opciones(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert payload[inyector.ENTRY_ID_FRECUENCIA] in inyector.OPCIONES_FRECUENCIA

    def test_valor_satisfaccion_en_escala(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert payload[inyector.ENTRY_ID_SATISFACCION] in inyector.ESCALA_1_5

    def test_valor_contacto_en_opciones(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert payload[inyector.ENTRY_ID_CONTACTO] in inyector.OPCIONES_CONTACTO

    def test_valor_recomendacion_en_opciones(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert payload[inyector.ENTRY_ID_RECOMENDACION] in inyector.OPCIONES_RECOMENDACION

    def test_intereses_cantidad_valida(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            intereses = payload[inyector.ENTRY_ID_INTERESES]
            assert 1 <= len(intereses) <= 3

    def test_intereses_en_pool(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            intereses = payload[inyector.ENTRY_ID_INTERESES]
            for interes in intereses:
                assert interes in inyector.POOL_INTERESES

    def test_intereses_sin_duplicados(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            intereses = payload[inyector.ENTRY_ID_INTERESES]
            assert len(intereses) == len(set(intereses))

    def test_comentario_no_vacio(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert len(payload[inyector.ENTRY_ID_COMENTARIO]) > 0

    def test_comentario_menor_o_igual_100(self):
        for _ in range(20):
            payload = inyector.generar_payload()
            assert len(payload[inyector.ENTRY_ID_COMENTARIO]) <= 100

    def test_tipo_datos_correctos(self):
        for _ in range(10):
            payload = inyector.generar_payload()
            assert isinstance(payload[inyector.ENTRY_ID_EDAD], str)
            assert isinstance(payload[inyector.ENTRY_ID_COLOR], str)
            assert isinstance(payload[inyector.ENTRY_ID_SATISFACCION], str)
            assert isinstance(payload[inyector.ENTRY_ID_INTERESES], list)
            assert isinstance(payload[inyector.ENTRY_ID_COMENTARIO], str)
