# DocuMind

Asistente inteligente de documentos basado en RAG (Retrieval-Augmented Generation), desarrollado en Python.

DocuMind permite cargar documentos PDF, extraer y fragmentar su contenido, generar embeddings multilingües, almacenarlos en una base de datos vectorial y responder preguntas utilizando Gemini.

## Versión actual

**0.7.0 - RAG Generation e integración con Gemini.**

## Tecnologías

- Python 3.11
- FastAPI y Uvicorn
- Pydantic y Pydantic Settings
- PyMuPDF
- Hugging Face Transformers
- PyTorch y NumPy
- ChromaDB
- Google GenAI SDK
- Pytest

## Arquitectura

1. **Procesamiento:** extracción de texto de documentos PDF.
2. **Fragmentación:** división del contenido en chunks con metadatos.
3. **Embeddings:** representación vectorial mediante multilingual-e5-small.
4. **Almacenamiento:** persistencia de embeddings en ChromaDB.
5. **Recuperación:** búsqueda semántica mediante similitud coseno.
6. **Generación:** Gemini genera respuestas fundamentadas en los fragmentos recuperados.

## Funcionalidades

- Validación de archivos PDF.
- Extracción de texto por página.
- Fragmentación con solapamiento.
- Generación y almacenamiento persistente de embeddings.
- Búsqueda semántica con filtros.
- Generación de respuestas mediante Gemini.
- Referencias a los fragmentos utilizados como fuentes.
- Respuesta controlada cuando no existe contexto relevante.

## Endpoints principales

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Información del servicio |
| GET | `/api/health` | Estado del servicio |
| POST | `/api/documents` | Procesamiento de PDF |
| POST | `/api/documents/index` | Procesamiento e indexación |
| POST | `/api/search` | Búsqueda semántica |
| POST | `/api/chat` | Preguntas y respuestas RAG |

## Instalación

Clona el repositorio:

```bash
git clone https://github.com/Reyes-codes/DocuMind.git
cd DocuMind
```

Crea y activa un entorno virtual:

```bash
python -m venv .venv
```

En Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instala las dependencias:

```bash
python -m pip install -r requirements.txt
```

## Configuración

Crea un archivo `.env` a partir de `.env.example` y configura tus variables:

```env
APP_VERSION=0.7.0
GEMINI_API_KEY=tu_api_key
GEMINI_MODEL=gemini-3.6-flash
```

No compartas tu API key ni subas el archivo `.env` al repositorio.

## Ejecución

```bash
uvicorn app.main:app --reload
```

La documentación interactiva de la API estará disponible en:

- `http://127.0.0.1:8000/docs`

## Ejemplo de consulta RAG

Solicitud a `POST /api/chat`:

```json
{
  "query": "¿Cuántas instancias contiene el dataset Iris?",
  "top_k": 5,
  "min_similarity": 0.35
}
```

La respuesta incluye el texto generado, el número de fuentes recuperadas y los metadatos de los fragmentos utilizados.

## Pruebas

```bash
python -m pytest -q
```

## Roadmap

- [x] Procesamiento y validación de documentos PDF.
- [x] Fragmentación y generación de embeddings.
- [x] Base de datos vectorial persistente.
- [x] Recuperación semántica avanzada.
- [x] Generación de respuestas con Gemini.
- [ ] Interfaz web.
- [ ] Seguridad y evaluación del sistema.
- [ ] Contenerización con Docker y documentación final.

## Autor

**Reyes-codes**

[GitHub](https://github.com/Reyes-codes)
