# FormData Injector

> **Herramienta educativa** que demuestra cómo automatizar el envío de datos a Formularios de Google mediante Python, utilizando `requests` y `Faker`.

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

`inyector.py` genera datos sintéticos aleatorios y los envía mediante peticiones HTTP POST a un formulario de Google Forms, simulando el comportamiento de un usuario que completa y envía el formulario.

**Características:**

- Generación de datos aleatorios con `Faker` (nombres, textos, etc.)
- Rotación de User-Agent para simular diferentes navegadores
- Reintentos automáticos con backoff exponencial ante errores de red
- Jitter aleatorio entre envíos para simular comportamiento humano
- Logging de resultados en archivo CSV
- Acepta número de iteraciones como argumento CLI

---

## Requisitos

- Python >= 3.11
- [uv](https://github.com/astral-sh/uv) (gestor de paquetes)

## Instalación

```bash
# Clonar el repositorio
git clone https://github.com/doncesar/InyeccionData.git
cd InyeccionData

# Instalar dependencias
uv sync
```

## Configuración

1. Abre el formulario de Google que quieras usar como destino.
2. Haz clic en "Enviar" → "Vista previa".
3. Abre DevTools (F12) → pestaña "Red".
4. Selecciona una opción en cada campo del formulario y observa las peticiones.
5. Busca los parámetros `entry.XXXXXXXXX` en la petición.
6. Edita `inyector.py` y reemplaza:
   - `[TU_FORM_ID]` con el ID de tu formulario
   - Los `entry.XXXXXXXXX` con los IDs reales de cada campo
   - Las opciones de ejemplo con las opciones reales de tu formulario

## Uso

```bash
# 5 envíos (por defecto)
uv run python inyector.py

# 10 envíos
uv run python inyector.py 10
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

## Estructura del proyecto

```
InyeccionData/
├── inyector.py       # Script principal (template educativo)
├── pyproject.toml    # Configuración del proyecto
├── uv.lock           # Lock de dependencias
├── ingesta_log.csv   # Log de resultados (se genera al ejecutar)
├── LICENSE           # Licencia MIT
└── README.md         # Este archivo
```

---

## Licencia

[MIT](LICENSE)
