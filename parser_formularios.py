"""Parser de Formularios de Google y generador de payloads sinteticos.

Herramienta educativa que:
  1. Lee el HTML de un Formulario de Google guardado como archivo local
  2. Parsea la variable JavaScript FB_LOAD_DATA_ para extraer la estructura
     del form (campos, tipos, opciones, secciones/paginas)
  3. Genera payloads sinteticos validos para testing de formularios propios

El parser extrae automaticamente:
  - Todos los entry IDs con prefijo "entry."
  - Tipos de campo (radio, checkboxes, escala lineal)
  - Opciones disponibles para cada campo
  - Numero de secciones/paginas
  - pageHistory necesario para enviar datos a todas las paginas

Sin argumentos, la demo usa un formulario sintetico embebido (sin red):

  uv run python parser_formularios.py            # demo con form de ejemplo
  uv run python parser_formularios.py form.html  # parsea tu propio form

Para obtener form.html: abre tu formulario en el navegador y usa
"Guardar pagina como..." (Ctrl+S). Usa SOLO formularios de tu propiedad.

Tambien se puede usar como modulo:

  from parser_formularios import analizar_formulario, generar_payload
"""
import json
import random
import re
import sys
from pathlib import Path

# Codigos de tipo de pregunta en Google Forms.
# FB_LOAD_DATA_ usa enteros para identificar el tipo de pregunta.
# Solo se parsean estos tres porque son los unicos que generan datos
# que se pueden enviar sinteticamente:
#   2 = opcion multiple (radio buttons)     → random.choice(opciones)
#   4 = casillas de verificacion (checkboxes) → random.sample(opciones, k)
#   5 = escala lineal                        → random.choice(["1".."5"])
# Otros tipos (0=texto corto, 1=parrafo, 3=desplegable, 8=seccion, etc.)
# se ignoran porque no generan datos o son solo elementos visuales.
TIPO_NOMBRE = {2: 'radio', 4: 'checkboxes', 5: 'escala'}


def analizar_formulario(html):
    """Parsea el HTML de un Formulario de Google y extrae su estructura.

    Google Forms incrusta la definicion completa del formulario en una
    variable JavaScript llamada FB_LOAD_DATA_ dentro del HTML de la
    pagina /viewform. Esta variable contiene un array anidado con
    todos los campos, sus tipos, opciones y saltos de seccion.

    Args:
        html: Contenido completo de la pagina HTML del formulario.

    Returns:
        dict con:
        - 'campos': lista de dicts con entry_id, pregunta, tipo, opciones,
                    pagina y scale_labels (si es escala).
        - 'total_paginas': numero de paginas/secciones del formulario.
        - 'page_history': string "0,1,...,N-1" para el parametro pageHistory
                          del POST (solo si total_paginas > 1).
    """
    # ── Extraccion de FB_LOAD_DATA_ ──

    # Buscamos el inicio de la asignacion FB_LOAD_DATA_ = [...];
    # Solo necesitamos la posicion donde empieza el array (despues del =).
    match = re.search(r'FB_LOAD_DATA_\s*=\s*', html)
    if not match:
        raise ValueError("No se encontro FB_LOAD_DATA_ en el HTML")

    start = match.end()

    # ¿Por que no usamos regex para extraer el array completo?
    #   r'FB_LOAD_DATA_\s*=\s*(\[.*?\])\s*;'
    # El problema es que .*? es non-greedy: se detiene en el PRIMER ']'
    # que encuentra. Como FB_LOAD_DATA_ tiene arrays anidados [[...], [...]],
    # .*? se detendria en el primer cierre interno y cortaria el JSON a
    # la mitad. La solucion es recorrer el string caracter por caracter
    # contando la profundidad de brackets.

    # Contador de profundidad de brackets.
    # depth=0 al inicio. Cada '[' incrementa, cada ']' decrementa.
    # Cuando depth vuelve a 0, encontramos el ']' que cierra el array
    # principal de FB_LOAD_DATA_.
    depth = 0
    end = start
    for i, ch in enumerate(html[start:], start=start):
        if ch == '[':
            depth += 1
        elif ch == ']':
            depth -= 1
            if depth == 0:
                end = i + 1  # +1 porque el slice es [start:end) exclusivo
                break
        elif ch == ';' and depth == 0:
            # Si encontramos ';' antes de que depth llegue a 0,
            # probablemente no era un array sino otra cosa.
            # Nos detenemos igual para no pasarnos.
            end = i
            break

    # Parseamos el JSON extraido.
    # html[start:end] contiene el array puro: [[...], ...]
    data = json.loads(html[start:end])

    # ── Navegacion de la estructura ──

    # La estructura de FB_LOAD_DATA_ es:
    #   [ [null, ["descripcion", [items...], "confirmacion"], "/forms", "Titulo", ...], ... ]
    #
    # data[0]     = bloque principal del formulario
    # data[0][1]  = [descripcion, items_array, confirmacion]
    # data[0][1][1] = array de items (cada item es una pregunta o header)
    #
    # Esta ruta se descubrio experimentalmente inspeccionando el JSON
    # de un formulario real guardado como HTML.
    items = data[0][1][1]

    campos = []
    pagina_actual = 0

    for item in items:
        # Cada item es un array de ~12 elementos.
        # Los indices relevantes son:
        #   item[0] = id interno del item (no se usa para el POST)
        #   item[1] = texto de la pregunta
        #   item[3] = tipo de pregunta (2, 4, 5, 8, etc.)
        #   item[4] = datos del entry (entry ID, opciones, validaciones)
        if not isinstance(item, list) or len(item) < 4:
            continue

        tipo = item[3]

        # Tipo 8 = section header (separador visual entre paginas).
        # No genera datos ni tiene entry ID. Su unica funcion es marcar
        # un salto de pagina. Incrementamos el contador y continuamos.
        if tipo == 8:
            pagina_actual += 1
            continue

        # Ignoramos tipos que no estan en TIPO_NOMBRE (0=texto, 1=parrafo,
        # 3=desplegable, 7=grid, 9=fecha, etc.). Estos tipos no generan
        # datos que podamos enviar sinteticamente de forma generica.
        if tipo not in TIPO_NOMBRE:
            continue

        entry_id = None
        opciones = []
        scale_labels = None

        # item[4] contiene la informacion sobre el entry ID y las opciones.
        # Su estructura varia segun el tipo de pregunta.
        entry_data = item[4]

        # Para tipos 2, 4 y 5, entry_data tiene la forma:
        #   [[entry_id, [opciones...], ...]]
        # Accedemos a entry_data[0] para obtener el array con el entry ID.
        if isinstance(entry_data, list) and len(entry_data) > 0:
            first = entry_data[0]
            if isinstance(first, list) and len(first) >= 2:
                # FB_LOAD_DATA_ guarda los entry IDs como enteros (ej: 1138820072).
                # Google Forms espera el prefijo "entry." en el POST
                # (ej: entry.1138820072). Sin este prefijo el POST es aceptado
                # pero los datos se ignoran silenciosamente.
                entry_id = "entry." + str(first[0])

                if tipo == 5:
                    # Escala lineal (tipo 5):
                    #   first[1] = [["1"], ["2"], ["3"], ["4"], ["5"]]
                    #   first[3] = ["Muy facil", "Muy dificil"] (labels de extremos)
                    # Las opciones son SIEMPRE strings ("1" no 1). Google Forms
                    # espera strings en el POST, no enteros.
                    opciones = [str(opt[0]) for opt in first[1] if isinstance(opt, list) and len(opt) > 0]
                    if len(first) > 3 and isinstance(first[3], list) and len(first[3]) == 2:
                        scale_labels = {'min': str(first[3][0]), 'max': str(first[3][1])}
                else:
                    # Radio (tipo 2) y Checkboxes (tipo 4):
                    #   first[1] = [["Rojo", null, null, null, 0], ["Azul", ...], ...]
                    # Cada opcion es un array donde opt[0] = texto de la opcion.
                    # Filtramos la opcion "Otro" que Google agrega automaticamente:
                    #   ["", null, null, null, 1]
                    #   - str(opt[0]) es "" (vacio) → se filtra naturalmente
                    opciones = [
                        str(opt[0]) for opt in first[1]
                        if isinstance(opt, list) and len(opt) > 0 and str(opt[0])
                    ]

        if entry_id and opciones:
            campos.append({
                'entry_id': entry_id,
                'pregunta': str(item[1]) if item[1] else '',
                'tipo': TIPO_NOMBRE.get(tipo, str(tipo)),
                'opciones': opciones,
                'pagina': pagina_actual,
                'scale_labels': scale_labels,
            })

    # Construccion de pageHistory:
    # Google Forms con multiples secciones requiere el parametro pageHistory
    # en el POST. Es un string con los indices de pagina separados por comas:
    #   "0,1,2,3,4" para un formulario de 5 paginas.
    # Sin este parametro, Google solo procesa los campos de la primera pagina.
    return {
        'campos': campos,
        'total_paginas': pagina_actual + 1,
        'page_history': ','.join(str(i) for i in range(pagina_actual + 1)),
    }


def generar_payload(estructura):
    """Genera un payload aleatorio a partir de la estructura del formulario.

    Para cada campo en la estructura:
    - Radio y Escala: random.choice(opciones) → devuelve un string
    - Checkboxes: random.sample(opciones, k=1..3) → devuelve una lista
      sin elementos repetidos

    random.sample() garantiza que no se seleccione la misma opcion dos veces
    (los checkboxes no permiten duplicados en Google Forms).

    Si el formulario tiene mas de una pagina, se agrega el parametro
    pageHistory con el formato "0,1,...,N-1". En formularios de una sola
    pagina, pageHistory se omite (es redundante).

    Args:
        estructura: dict retornado por analizar_formulario().

    Returns:
        dict listo para usar como data= en requests.post().
        Las claves son "entry.XXXXXXXX" y opcionalmente "pageHistory".
    """
    payload = {}

    for campo in estructura['campos']:
        if campo['tipo'] == 'checkboxes':
            # Para checkboxes usamos random.sample() que:
            # 1. No repite elementos (cada opcion se selecciona max 1 vez)
            # 2. Devuelve una lista (requests la codifica como multiples
            #    parametros con el mismo nombre, que es como Google Forms
            #    espera las casillas de verificacion)
            k = random.randint(1, min(3, len(campo['opciones'])))
            payload[campo['entry_id']] = random.sample(campo['opciones'], k=k)
        else:
            # Radio y escala: random.choice() devuelve un string simple.
            # requests lo codifica como un solo parametro en el POST.
            payload[campo['entry_id']] = random.choice(campo['opciones'])

    # pageHistory solo se agrega si el form tiene mas de 1 pagina.
    # En forms single-page, agregarlo no causa error pero es innecesario.
    if estructura['total_paginas'] > 1:
        payload['pageHistory'] = estructura['page_history']

    return payload


# ── Demo ──

# Formulario sintetico de ejemplo para ejecutar sin red ni archivos.
# Solo un campo radio para mantener la demo minimalista.
_DATOS_DEMO = [[None, ["Encuesta demo", [
    [100, "Color favorito?", None, 2, [["e111111", [
        ["Rojo", None, None, None, 0],
        ["Azul", None, None, None, 0],
    ], 1, None, None, None, None, None, 0]],
     None, None, None, None, None, None, [None, ""]],
], ["Gracias"]], "/forms", "Demo"]]

DEMO_HTML = f"""<html><script>
FB_LOAD_DATA_ = {json.dumps(_DATOS_DEMO)};
</script></html>"""


if __name__ == "__main__":
    # Con argumento se parsea ese archivo (tu propio form guardado como HTML).
    # Sin argumento se usa el formulario sintetico embebido.
    html = Path(sys.argv[1]).read_text(encoding='utf-8') if len(sys.argv) > 1 else DEMO_HTML

    estructura = analizar_formulario(html)
    print(f"Formulario detectado: {estructura['total_paginas']} pagina(s), "
          f"{len(estructura['campos'])} campo(s)")
    if estructura['total_paginas'] > 1:
        print(f"pageHistory: {estructura['page_history']}")

    print("\nCampos parseados:")
    print(json.dumps(estructura['campos'], indent=2, ensure_ascii=False))

    print("\nEjemplo de payload sintetico:")
    print(json.dumps(generar_payload(estructura), indent=2, ensure_ascii=False))
