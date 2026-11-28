
# DocuMind

Asistente inteligente de documentos basado en RAG
(Retrieval-Augmented Generation), desarrollado en Python.

## Objetivo

Desarrollar una aplicación que permita cargar documentos PDF,
procesar su contenido y responder preguntas utilizando la
información de los documentos como fuente de conocimiento.

## Versión actual

0.3.0 - Chunking y tokenización.

## Tecnologías implementadas

- Python 3.11
- FastAPI
- Uvicorn
- Pydantic
- PyMuPDF
- Python-multipart
- Pytest
- Git
- Hugging Face Transformers
- Tokenizador multilingual-e5-small

## Funcionalidades actuales

- Servidor backend mediante FastAPI.
- Endpoint de verificación del estado del servidor.
- Carga de documentos PDF.
- Validación de extensión, tipo MIME y firma binaria.
- Límite de 20 MB por documento.
- Límite de 200 páginas por documento.
- Detección de documentos protegidos por contraseña.
- Extracción de texto por página.
- Identificación de páginas sin texto extraíble.
- Respuestas estructuradas en formato JSON.
- Pruebas automatizadas.
- Tokenización multilingüe.
- Fragmentación de texto de hasta 300 tokens.
- Solapamiento de 50 tokens.
- Fragmentación independiente por página.
- Identificadores UUID para los chunks.
- Conservación de metadatos y posiciones originales.


## Instalación

Crear el entorno virtual:

```powershell
python -m venv .venv
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Instalar las dependencias:

```powershell
python -m pip install -r requirements.txt
```

Crear el archivo de configuración:

```powershell
Copy-Item .env.example .env
```

## Ejecución

```powershell
python -m uvicorn app.main:app --reload
```

Servidor local: http://127.0.0.1:8000

Documentación Swagger: http://127.0.0.1:8000/docs

## Endpoints disponibles

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | / | Ruta principal |
| GET | /api/health | Estado del servidor |
| POST | /api/documents | Procesamiento de PDF |
| POST | /api/documents/chunks | Extracción y fragmentación de PDF |

## Pruebas automatizadas

```powershell
python -m pytest -v
```

## Limitaciones actuales

- No se ha implementado OCR.
- No existe almacenamiento permanente de documentos.
- No se han incorporado embeddings.
- No se ha implementado la búsqueda semántica.
- No se ha integrado un modelo de lenguaje.
- El procesamiento de PDF es síncrono.

## Roadmap

- [x] Fase 1: Configuración del proyecto.
- [x] Fase 2: Procesamiento de documentos PDF.
- [x] Fase 3: Chunking y tokenización.
- [ ] Fase 4: Generación de embeddings.
- [ ] Fase 5: Indexación vectorial.
- [ ] Fase 6: Recuperación semántica.
- [ ] Fase 7: Integración del LLM.
- [ ] Fase 8: Pipeline RAG y referencias.
- [ ] Fase 9: Interfaz web.
- [ ] Fase 10: Seguridad y evaluación.
- [ ] Fase 11: Dockerización y documentación.

## Estado del proyecto

En desarrollo.
