# Form Automatizador

> **Herramienta educativa** que demuestra como automatizar el envio de datos sinteticos a Formularios de Google mediante Python, utilizando `requests` y `Faker`.

**AVISO IMPORTANTE**

> Esta herramienta es **exclusivamente para fines educativos y de aprendizaje**.
>
> - Úsala **SOLO** en formularios de tu propiedad o con permiso explícito del propietario.
> - No la uses para enviar datos falsos a formularios ajenos.
> - No la uses para contaminar encuestas, investigaciones o recolección de datos reales.
> - El mal uso de esta herramienta puede violar los Términos de Servicio de Google.
>
> **El autor no se hace responsable por el uso indebido de este software.**

---

## ¿Qué hace?

`form_automatizador.py` genera datos sinteticos aleatorios y los envia mediante peticiones HTTP POST a un formulario de Google Forms, simulando el comportamiento de un usuario que completa y envia el formulario.

**Características:**

- Generación de datos aleatorios con `Faker` (nombres, textos, etc.)
- Rotación de User-Agent para simular diferentes navegadores
- Reintentos automáticos con backoff exponencial ante errores de red
- Jitter aleatorio entre envíos para simular comportamiento humano
- Logging de resultados en archivo CSV
- Acepta número de iteraciones como argumento CLI
- Suite de tests con pytest (39 tests)

---

## Parser de formularios

`parser_formularios.py` extrae la estructura completa de un Formulario de Google
a partir de su HTML (variable JavaScript `FB_LOAD_DATA_`) y genera payloads
sinteticos validos para testing de formularios propios:

- Entry IDs (`entry.XXXXXXXXX`) de todos los campos
- Tipos de campo (radio, checkboxes, escala lineal) y sus opciones
- Numero de secciones y el parametro `pageHistory` para forms multi-pagina
- Payloads sinteticos con checkboxes sin repetir y escalas como strings

Es **stdlib puro** (sin dependencias) y no hace ninguna peticion de red.

### Como obtener el HTML de tu formulario

1. Abre tu formulario en el navegador.
2. "Guardar pagina como..." (Ctrl+S) → guarda `form.html`.
3. Ejecuta el parser apuntando a ese archivo.

### Uso

```bash
# Demo con un formulario sintetico embebido (sin red, sin archivos)
uv run python parser_formularios.py

# Parsear tu propio formulario guardado como HTML
uv run python parser_formularios.py form.html
```

La salida muestra la estructura detectada y un ejemplo de payload generado:

```
Formulario detectado: 1 pagina(s), 1 campo(s)

Campos parseados:
[
  {
    "entry_id": "entry.e111111",
    "pregunta": "Color favorito?",
    "tipo": "radio",
    "opciones": ["Rojo", "Azul"],
    "pagina": 0,
    "scale_labels": null
  }
]

Ejemplo de payload sintetico:
{
  "entry.e111111": "Azul"
}
```

Tambien se puede importar como modulo:

```python
from parser_formularios import analizar_formulario, generar_payload
```

---

## Requisitos

- Python >= 3.11
- [uv](https://github.com/astral-sh/uv) (gestor de paquetes)

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/Cesar-RG/form-automatizador.git
cd form-automatizador

# Instalar dependencias
uv sync
```

## Configuración

1. Abre el formulario de Google que quieras usar como destino.
2. Haz clic en "Enviar" → "Vista previa".
3. Abre DevTools (F12) → pestaña "Red".
4. Selecciona una opción en cada campo del formulario y observa las peticiones.
5. Busca los parámetros `entry.XXXXXXXXX` en la petición.
6. Edita `form_automatizador.py` y reemplaza:
   - `[TU_FORM_ID]` con el ID de tu formulario
   - Los `entry.XXXXXXXXX` con los IDs reales de cada campo
   - Las opciones de ejemplo con las opciones reales de tu formulario

## Uso

```bash
# 5 envíos (por defecto)
uv run python form_automatizador.py

# 10 envíos
uv run python form_automatizador.py 10
```

### Salida esperada

```
=== Iteración 1/5 ===
{
  "entry.XXXXXXXXX": "25-34",
  "entry.XXXXXXXXX": "Azul",
  "entry.XXXXXXXXX": "Semanal",
  "entry.XXXXXXXXX": "4",
  "entry.XXXXXXXXX": [
    "Música",
    "Tecnología"
  ],
  "entry.XXXXXXXXX": "Email",
  "entry.XXXXXXXXX": "Sí",
  "entry.XXXXXXXXX": "Lorem ipsum dolor sit amet..."
}
  OK - Envío exitoso.

=== Iteración 2/5 ===
...
```

Los resultados se guardan en `ingesta_log.csv`.

---

## Tests

El proyecto incluye una suite de tests con pytest que verifica:

- **Generacion de payload**: valores dentro de opciones validas, tipos correctos, cantidad de checkboxes (1-3 items), sin duplicados
- **Logging**: creacion de archivo CSV, escritura de encabezados y filas
- **Parser**: extraccion de `FB_LOAD_DATA_`, tipos de campo, filtro de la opcion "Otro", paginas y `pageHistory` (con datos sinteticos, sin red)

```bash
# Ejecutar todos los tests
uv run pytest tests/ -v

# Ejecutar tests especificos
uv run pytest tests/test_parser.py -v
```

---

## Estructura del proyecto

```
form-automatizador/
├── form_automatizador.py  # Script principal (template educativo)
├── parser_formularios.py  # Parser de formularios + payloads sinteticos (stdlib puro)
├── pyproject.toml         # Configuracion del proyecto
├── uv.lock                # Lock de dependencias
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Fixtures compartidos
│   ├── test_payload.py    # Tests de generacion de payload
│   ├── test_log.py        # Tests de logging CSV
│   └── test_parser.py     # Tests del parser (sinteticos, sin red)
├── .gitignore
├── LICENSE
└── README.md
```

---

## Licencia

[MIT](LICENSE)
