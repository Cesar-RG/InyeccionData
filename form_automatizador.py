"""
FormData Injector — Herramienta educativa
=========================================
Proposito: Demostrar como funciona el envio de datos por POST
a Formularios de Google mediante Python, requests y Faker.

AVISO: Solo para fines educativos y de aprendizaje.
Usa esta herramienta UNICAMENTE en formularios de tu propiedad
o con permiso explicito del propietario.

No la uses para:
  - Enviar datos falsos a formularios ajenos
  - Contaminar encuestas o investigaciones reales
  - Violar terminos de servicio de cualquier plataforma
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
# CONFIGURACION — Personaliza estos valores
# ──────────────────────────────────────────────

# URL de tu formulario:
#  1. Abre tu formulario en Google Forms
#  2. Haz clic en "Enviar" -> "Vista previa"
#  3. Copia la URL y cambia 'viewform' por 'formResponse'
#
# formResponse: endpoint que recibe y procesa las respuestas.
# Si envias un POST a esta URL, Google guarda los datos como
# si un usuario hubiera completado el formulario manualmente.
FORM_URL = "https://docs.google.com/forms/d/e/[TU_FORM_ID]/formResponse"

# Si tu formulario tiene varias secciones/paginas, Google espera el
# parametro pageHistory en el POST. Por ejemplo: pageHistory=0,1,2
# para un formulario de 3 paginas. Sin este parametro, Google solo
# procesa los campos de la primera pagina. Agrega pageHistory al
# payload en generar_payload() si tu form es multi-seccion.
#
# ADVERTENCIA: Google Forms detecta y bloquea IPs que envian muchas
# peticiones en poco tiempo. El script incluye jitter (1-3s) entre
# envios y User-Agents rotativos para mitigarlo, pero si envias
# cientos de iteraciones seguidas tu IP puede ser bloqueada
# temporalmente. Espacia los envios o usa pocas iteraciones.

# ─── Entry IDs ────────────────────────────────
# Los entry IDs son identificadores unicos que Google Forms asigna
# a cada campo del formulario. Se encuentran inspeccionando el trafico
# de red (DevTools -> Red) al enviar el formulario manualmente.
# Cada campo (edad, color, frecuencia, etc.) tiene su propio entry ID.
#
# Para encontrar los IDs:
#  1. Abre el formulario en modo vista previa
#  2. Abre DevTools (F12) -> Red
#  3. Selecciona una opcion y busca 'entry.' en las peticiones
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
# Sustituye estos valores por las opciones reales de tu formulario.
# IMPORTANTE: cada valor debe coincidir EXACTAMENTE con el texto
# de la opcion en el formulario (incluyendo acentos y mayusculas).
# Si envias un string que no coincide, Google respondera HTTP 400.
OPCIONES_EDAD = ["18-24", "25-34", "35-44", "45 o mas"]
OPCIONES_COLOR = ["Rojo", "Azul", "Verde", "Amarillo", "Negro", "Blanco"]
OPCIONES_FRECUENCIA = ["Diario", "Semanal", "Mensual", "Nunca"]
OPCIONES_CONTACTO = ["Email", "Telefono", "WhatsApp", "Redes sociales"]
OPCIONES_RECOMENDACION = ["Si", "No", "Tal vez"]

# Escala lineal: aunque sean valores numericos, Google Forms espera
# strings ("1", no 1). Las opciones deben coincidir exactamente.
ESCALA_1_5 = ["1", "2", "3", "4", "5"]

# Para campos de seleccion multiple (checkboxes). Se usa random.sample
# para elegir un subconjunto SIN REPETIR elementos.
POOL_INTERESES = [
    "Deportes",
    "Musica",
    "Tecnologia",
    "Lectura",
    "Viajes",
    "Cocina",
]

# ⚠️  Si ejecutas el script sin configurar los valores de arriba,
#    las peticiones fallaran (HTTP 400 o 404). Es esperado.
#    Lee la seccion CONFIGURACION del README.md para saber como
#    adaptarlo a tu formulario.


# ─────────────── NO MODIFICAR DE AQUI EN ADELANTE ───────────────


# Faker genera datos ficticios con apariencia real (nombres, textos, etc.).
# locale 'es_ES' para datos en espanol.
fake = Faker('es_ES')

# Archivo CSV donde se registra cada envio (OK o ERROR, con detalle).
# Util para revisar resultados sin depender de la salida en consola.
# Se genera automaticamente al ejecutar. Si quieres empezar de cero,
# simplemente borra el archivo manualmente.
LOG_FILE = Path("ingesta_log.csv")

# Lista de User-Agents reales de distintos navegadores y sistemas operativos.
# Se rotan aleatoriamente en cada peticion para que Google no detecte
# que todas las solicitudes vienen del mismo script (python-requests/2.32.0).
USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/125.0.0.0 Safari/537.36",
]


def generar_payload():
    """Construye un diccionario con valores aleatorios para cada campo.

    Los valores se eligen de las listas definidas en CONFIGURACION.
    Para campos de seleccion multiple (checkboxes) se elige un subconjunto
    aleatorio de 1 a 3 elementos sin repetir.

    Returns:
        dict: Mapeo entry_id -> valor(es) aleatorio(s)
    """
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
    """Crea el archivo CSV con encabezados si no existe.

    Si el archivo ya existe (de ejecuciones anteriores), no lo sobrescribe.
    Esto permite mantener un historico acumulado de todos los envios.
    """
    if not LOG_FILE.exists():
        with open(LOG_FILE, mode='w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["fecha_hora", "iteracion", "status", "detalle"])


def log_resultado(iteracion, status, detalle):
    """Agrega una fila al CSV con el resultado de un envio.

    Cada fila contiene: fecha_hora, numero de iteracion,
    estado (OK/ERROR) y detalle del error (vacio si fue exitoso).
    """
    with open(LOG_FILE, mode='a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([datetime.now().isoformat(), iteracion, status, detalle])


def ejecutar(iteraciones=5, reintentos=3):
    """Bucle principal de envio.

    Por cada iteracion:
      1. Elige un User-Agent aleatorio
      2. Genera un payload aleatorio
      3. Envia via POST a FORM_URL
      4. Si falla (HTTP != 200 o error de red), reintenta hasta N veces
         con espera exponencial (backoff) para no saturar el servidor
      5. Entre iteraciones espera un tiempo aleatorio (jitter) para
         simular comportamiento humano
      6. Cada resultado se registra en el CSV (LOG_FILE)

    Args:
        iteraciones: Numero de envios a realizar
        reintentos: Maximo de reintentos por envio fallido
    """
    init_log()
    session = requests.Session()

    for i in range(1, iteraciones + 1):
        session.headers.update({"User-Agent": random.choice(USER_AGENTS)})
        payload = generar_payload()
        exito = False

        print(f"\n=== Iteracion {i}/{iteraciones} ===")
        print(json.dumps(payload, indent=2, ensure_ascii=False))

        for intento in range(1, reintentos + 1):
            try:
                # timeout=15: si Google no responde en 15 segundos,
                # se lanza una excepcion RequestException y se reintenta.
                response = session.post(FORM_URL, data=payload, timeout=15)
                if response.status_code == 200:
                    print(f"  OK - Envio exitoso.")
                    log_resultado(i, "OK", "")
                    exito = True
                    break
                else:
                    print(f"  Fallo: HTTP {response.status_code} (intento {intento}/{reintentos})")
                    log_resultado(i, "ERROR", f"HTTP {response.status_code}")
            except requests.RequestException as e:
                print(f"  Fallo de conexion: {e} (intento {intento}/{reintentos})")
                log_resultado(i, "ERROR", str(e))

            if intento < reintentos:
                # Backoff exponencial: la espera entre reintentos crece
                # con cada intento. Formula: 2^intento + fraccion aleatoria.
                # Intento 1: ~2s, Intento 2: ~4s, Intento 3: ~8s
                espera = 2 ** intento + random.uniform(0, 1)
                time.sleep(espera)

        if not exito:
            print(f"  Reintentos agotados.")

        # Jitter: pausa aleatoria entre envios (1-3s) para evitar un
        # patron regular que Google podria detectar como trafico automatizado.
        time.sleep(random.uniform(1, 3))


if __name__ == "__main__":
    # Toma el numero de iteraciones desde el argumento CLI.
    # Uso: uv run python inyector.py 10
    # Si no se pasa argumento, usa 5 por defecto.
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    ejecutar(n)
