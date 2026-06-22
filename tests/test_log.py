import csv
from pathlib import Path

import form_automatizador


class TestInitLog:

    def test_crea_archivo_si_no_existe(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)
        assert not log_path.exists()

        form_automatizador.init_log()

        assert log_path.exists()
        assert log_path.is_file()

    def test_escribe_encabezados(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)

        form_automatizador.init_log()

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        assert len(filas) == 1
        assert filas[0] == ["fecha_hora", "iteracion", "status", "detalle"]

    def test_no_sobrescribe_si_existe(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)

        form_automatizador.init_log()
        form_automatizador.init_log()

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        assert len(filas) == 1


class TestLogResultado:

    def test_agrega_fila(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)
        form_automatizador.init_log()

        form_automatizador.log_resultado(1, "OK", "")

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        assert len(filas) == 2

    def test_fila_tiene_cuatro_columnas(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)
        form_automatizador.init_log()

        form_automatizador.log_resultado(5, "ERROR", "HTTP 400")

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        assert len(filas[1]) == 4

    def test_fila_contiene_valores_correctos(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)
        form_automatizador.init_log()

        form_automatizador.log_resultado(3, "ERROR", "HTTP 500")

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        assert filas[1][1] == "3"
        assert filas[1][2] == "ERROR"
        assert filas[1][3] == "HTTP 500"

    def test_fecha_hora_iso(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)
        form_automatizador.init_log()

        form_automatizador.log_resultado(1, "OK", "")

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        fecha = filas[1][0]
        assert "T" in fecha
        assert len(fecha) > 10

    def test_multiples_filas(self, monkeypatch, tmp_path):
        log_path = tmp_path / "test_log.csv"
        monkeypatch.setattr(form_automatizador, "LOG_FILE", log_path)
        form_automatizador.init_log()

        for i in range(5):
            form_automatizador.log_resultado(i + 1, "OK", "")

        with open(log_path, newline="", encoding="utf-8") as f:
            reader = csv.reader(f)
            filas = list(reader)

        assert len(filas) == 6
