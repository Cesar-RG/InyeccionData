"""
FormData Injector — Herramienta educativa
=========================================
Propósito: Demostrar cómo funciona el envío de datos por POST
a Formularios de Google mediante Python, requests y Faker.

AVISO: Solo para fines educativos y de aprendizaje.
Usa esta herramienta ÚNICAMENTE en formularios de tu propiedad
o con permiso explícito del propietario.

No la uses para:
  - Enviar datos falsos a formularios ajenos
  - Contaminar encuestas o investigaciones reales
  - Violar términos de servicio de cualquier plataforma
"""

import csv
import json
import sys
import time
import random
from pathlib import Path
from datetime import datetime

import requests
from faker import Faker


# ──────────────────────────────────────────────
# CONFIGURACIÓN — Personaliza estos valores
# ──────────────────────────────────────────────

# URL de tu formulario:
#  1. Abre tu formulario en Google Forms
#  2. Haz clic en "Enviar" -> "Vista previa"
#  3. Copia la URL y cambia 'viewform' por 'formResponse'
FORM_URL = "https://docs.google.com/forms/d/e/[TU_FORM_ID]/formResponse"

# ─── Entry IDs ────────────────────────────────
# Para encontrar los IDs:
#  1. Abre el formulario en modo vista previa
#  2. Abre DevTools (F12) -> Red
#  3. Selecciona una opción y busca 'entry.' en las peticiones
#  4. Reemplaza los valores de ejemplo abajo
ENTRY_ID_EDAD          = "entry.XXXXXXXXX"
ENTRY_ID_COLOR         = "entry.XXXXXXXXX"
ENTRY_ID_FRECUENCIA    = "entry.XXXXXXXXX"
ENTRY_ID_SATISFACCION  = "entry.XXXXXXXXX"
ENTRY_ID_INTERESES     = "entry.XXXXXXXXX"
ENTRY_ID_CONTACTO      = "entry.XXXXXXXXX"
ENTRY_ID_RECOMENDACION = "entry.XXXXXXXXX"
ENTRY_ID_COMENTARIO    = "entry.XXXXXXXXX"

# ─── Opciones disponibles ────────────────────
# Sustituye estos valores por las opciones reales de tu formulario
OPCIONES_EDAD = ["18-24", "25-34", "35-44", "45 o más"]
OPCIONES_COLOR = ["Rojo", "Azul", "Verde", "Amarillo", "Negro", "Blanco"]
OPCIONES_FRECUENCIA = ["Diario", "Semanal", "Mensual", "Nunca"]
OPCIONES_CONTACTO = ["Email", "Teléfono", "WhatsApp", "Redes sociales"]
OPCIONES_RECOMENDACION = ["Sí", "No", "Tal vez"]
ESCALA_1_5 = ["1", "2", "3", "4", "5"]

POOL_INTERESES = [
    "Deportes",
    "Música",
    "Tecnología",
    "Lectura",
    "Viajes",
    "Cocina",
]

# ─────────── NO MODIFICAR DE AQUÍ EN ADELANTE ───────────


fake = Faker('es_ES')
LOG_FILE = Path("ingesta_log.csv")

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]


def generar_payload():
    intereses_elegidos = random.sample(POOL_INTERESES, k=random.randint(1, 3))

    return {
        ENTRY_ID_EDAD:         random.choice(OPCIONES_EDAD),
        ENTRY_ID_COLOR:        random.choice(OPCIONES_COLOR),
        ENTRY_ID_FRECUENCIA:   random.choice(OPCIONES_FRECUENCIA),
        ENTRY_ID_SATISFACCION: random.choice(ESCALA_1_5),
        ENTRY_ID_INTERESES:    intereses_elegidos,
        ENTRY_ID_CONTACTO:     random.choice(OPCIONES_CONTACTO),
        ENTRY_ID_RECOMENDACION: random.choice(OPCIONES_RECOMENDACION),
        ENTRY_ID_COMENTARIO:   fake.text(max_nb_chars=100),
    }


def init_log():
    if not LOG_FILE.exists():
        with open(LOG_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["fecha_hora", "iteracion", "status", "detalle"])


def log_resultado(iteracion, status, detalle):
    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), iteracion, status, detalle])


def ejecutar(iteraciones=5, reintentos=3):
    init_log()
    session = requests.Session()

    for i in range(1, iteraciones + 1):
        session.headers.update({"User-Agent": random.choice(USER_AGENTS)})
        payload = generar_payload()
        exito = False

        print(f"\n=== Iteración {i}/{iteraciones} ===")
        print(json.dumps(payload, indent=2, ensure_ascii=False))

        for intento in range(1, reintentos + 1):
            try:
                response = session.post(FORM_URL, data=payload, timeout=15)
                if response.status_code == 200:
                    print(f"  OK - Envío exitoso.")
                    log_resultado(i, "OK", "")
                    exito = True
                    break
                else:
                    print(f"  Fallo: HTTP {response.status_code} (intento {intento}/{reintentos})")
                    log_resultado(i, "ERROR", f"HTTP {response.status_code}")
            except requests.RequestException as e:
                print(f"  Fallo de conexión: {e} (intento {intento}/{reintentos})")
                log_resultado(i, "ERROR", str(e))

            if intento < reintentos:
                espera = 2 ** intento + random.uniform(0, 1)
                time.sleep(espera)

        if not exito:
            print(f"  Reintentos agotados.")

        time.sleep(random.uniform(1, 3))


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    ejecutar(n)
