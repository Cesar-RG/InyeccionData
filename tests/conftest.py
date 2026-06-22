import pytest


@pytest.fixture(autouse=True)
def entry_ids_unicos(monkeypatch):
    monkeypatch.setattr("form_automatizador.ENTRY_ID_EDAD", "entry.111111111")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_COLOR", "entry.222222222")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_FRECUENCIA", "entry.333333333")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_SATISFACCION", "entry.444444444")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_INTERESES", "entry.555555555")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_CONTACTO", "entry.666666666")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_RECOMENDACION", "entry.777777777")
    monkeypatch.setattr("form_automatizador.ENTRY_ID_COMENTARIO", "entry.888888888")


@pytest.fixture
def opciones_edad():
    return ["18-24", "25-34", "35-44", "45 o mas"]


@pytest.fixture
def opciones_color():
    return ["Rojo", "Azul", "Verde", "Amarillo", "Negro", "Blanco"]


@pytest.fixture
def opciones_frecuencia():
    return ["Diario", "Semanal", "Mensual", "Nunca"]


@pytest.fixture
def opciones_contacto():
    return ["Email", "Telefono", "WhatsApp", "Redes sociales"]


@pytest.fixture
def opciones_recomendacion():
    return ["Si", "No", "Tal vez"]


@pytest.fixture
def escala_1_5():
    return ["1", "2", "3", "4", "5"]


@pytest.fixture
def pool_intereses():
    return ["Deportes", "Musica", "Tecnologia", "Lectura", "Viajes", "Cocina"]
