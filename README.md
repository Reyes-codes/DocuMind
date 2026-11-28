
# DocuMind

Asistente inteligente de documentos basado en RAG (Retrieval-Augmented Generation), desarrollado en Python.

DocuMind es un proyecto que busca permitir la carga de documentos PDF, procesar su contenido y utilizarlo como fuente de conocimiento para responder preguntas.

Actualmente, el proyecto implementa el procesamiento de documentos, fragmentación de texto y generación de representaciones vectoriales (*embeddings*).

## Objetivo

Desarrollar una aplicación capaz de procesar documentos PDF, transformar su contenido en fragmentos de texto y generar representaciones vectoriales que permitan implementar posteriormente un sistema de recuperación semántica y generación aumentada por recuperación (RAG).

## Versión actual

**0.4.0 - Generación de embeddings.**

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
- PyTorch
- NumPy
- Modelo `intfloat/multilingual-e5-small`

## Funcionalidades actuales

### Procesamiento de documentos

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

### Fragmentación y tokenización

- Tokenización multilingüe mediante Hugging Face Transformers.
- Fragmentación de texto de hasta 300 tokens.
- Solapamiento de 50 tokens entre fragmentos.
- Fragmentación independiente por página.
- Identificadores UUID para los chunks.
- Conservación de metadatos y posiciones originales.
- Validación de límites de fragmentación.

### Generación de embeddings

- Generación de embeddings mediante `intfloat/multilingual-e5-small`.
- Vectores de 384 dimensiones.
- Normalización L2 de los vectores.
- Procesamiento por lotes (*batch processing*).
- Uso de prefijos `passage:` para fragmentos documentales.
- Uso de prefijos `query:` para consultas.
- Conservación de metadatos asociados a cada fragmento.
- Inferencia optimizada mediante `torch.inference_mode()`.
- Carga del modelo en memoria mediante caché.

### Calidad y pruebas

- Pruebas automatizadas con Pytest.
- Pruebas unitarias para procesamiento, fragmentación y embeddings.
- Pruebas con modelos simulados (*mocking*).
- Validación de dimensiones y normalización de vectores.

## Instalación

Clonar el repositorio:

```powershell
git clone <URL_DEL_REPOSITORIO>
cd DocuMind
```

Crear el entorno virtual:

```powershell
python -m venv .venv
```

Activar el entorno virtual:

```powershell
.\.venv\Scripts\Activate.ps1
```

Actualizar pip:

```powershell
python -m pip install --upgrade pip
```

Instalar las dependencias:

```powershell
python -m pip install -r requirements.txt
```

Crear el archivo de configuración:

```powershell
Copy-Item .env.example .env
```

**Nota:** La primera ejecución de la generación de embeddings puede descargar el modelo `intfloat/multilingual-e5-small` desde Hugging Face. El modelo se almacena en caché local para reutilizarlo posteriormente.

## Ejecución

Iniciar el servidor:

```powershell
python -m uvicorn app.main:app --reload
```

Servidor local:

http://127.0.0.1:8000

Documentación interactiva Swagger:

http://127.0.0.1:8000/docs

## Endpoints disponibles

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Ruta principal |
| GET | `/api/health` | Estado del servidor |
| POST | `/api/documents` | Procesamiento de PDF |
| POST | `/api/documents/chunks` | Extracción y fragmentación de PDF |

## Pruebas automatizadas

Ejecutar todas las pruebas:

```powershell
python -m pytest -v
```

Ejecutar las pruebas en modo resumido:

```powershell
python -m pytest -q
```

## Configuración del modelo

DocuMind utiliza el modelo:

`intfloat/multilingual-e5-small`

Características principales:

| Característica | Valor |
|---|---|
| Arquitectura | Transformer |
| Dimensiones del embedding | 384 |
| Modelo multilingüe | Sí |
| Normalización | L2 |
| Prefijo documental | `passage:` |
| Prefijo de consulta | `query:` |
| Procesamiento por lotes | Sí |

## Limitaciones actuales

- No se ha implementado OCR para documentos escaneados.
- No existe almacenamiento permanente de documentos ni embeddings.
- No se ha implementado indexación vectorial.
- Todavía no existe recuperación semántica de información.
- No se ha integrado un modelo de lenguaje (LLM).
- El procesamiento de PDF es síncrono.
- Los embeddings se generan, pero todavía no se utilizan para recuperar fragmentos relevantes.

## Roadmap

- [x] Fase 1: Configuración del proyecto.
- [x] Fase 2: Procesamiento de documentos PDF.
- [x] Fase 3: Chunking y tokenización.
- [x] Fase 4: Generación de embeddings.
- [ ] Fase 5: Indexación vectorial.
- [ ] Fase 6: Recuperación semántica.
- [ ] Fase 7: Integración del LLM.
- [ ] Fase 8: Pipeline RAG y referencias.
- [ ] Fase 9: Interfaz web.
- [ ] Fase 10: Seguridad y evaluación.
- [ ] Fase 11: Dockerización y documentación.

## Estado del proyecto

En desarrollo activo.

DocuMind se encuentra actualmente en la fase de implementación de su infraestructura de recuperación de información basada en representaciones vectoriales.