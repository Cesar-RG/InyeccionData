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
- Suite de tests con pytest (21 tests)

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

```bash
# Ejecutar todos los tests
uv run pytest tests/ -v

# Ejecutar tests especificos
uv run pytest tests/test_payload.py -v
```

---

## Estructura del proyecto

```
form-automatizador/
├── form_automatizador.py  # Script principal (template educativo)
├── pyproject.toml         # Configuracion del proyecto
├── uv.lock                # Lock de dependencias
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Fixtures compartidos
│   ├── test_payload.py    # Tests de generacion de payload
│   └── test_log.py        # Tests de logging CSV
├── ingesta_log.csv        # Log de resultados (se genera al ejecutar)
├── .gitignore
├── LICENSE
└── README.md
```

---

## Licencia

[MIT](LICENSE)
