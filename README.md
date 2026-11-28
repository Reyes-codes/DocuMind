# DocuMind

Asistente inteligente de documentos basado en RAG
(Retrieval-Augmented Generation), desarrollado en Python.

DocuMind permite procesar documentos PDF, dividir su contenido
en fragmentos, generar embeddings multilingues y almacenarlos
en una base de datos vectorial para realizar busquedas semanticas.

## Version actual

0.6.0 - Recuperación semántica avanzada.

## Tecnologias

- Python 3.11
- FastAPI y Uvicorn
- Pydantic y Pydantic Settings
- PyMuPDF
- Python-multipart
- Hugging Face Transformers
- PyTorch y NumPy
- ChromaDB
- Pytest
- Modelo `intfloat/multilingual-e5-small`

## Funcionalidades

### Procesamiento de documentos

- Carga de documentos PDF.
- Validacion de extension, tipo MIME y firma binaria.
- Limite de 20 MB por documento.
- Limite de 200 paginas por documento.
- Deteccion de documentos protegidos por contrasena.
- Extraccion de texto por pagina.
- Identificacion de paginas sin texto extraible.

### Fragmentacion y tokenizacion

- Tokenizacion multilingue.
- Fragmentos de hasta 300 tokens.
- Solapamiento de 50 tokens.
- Fragmentacion independiente por pagina.
- Identificadores UUID para los fragmentos.
- Conservacion de metadatos y posiciones originales.

### Generacion de embeddings

- Modelo `intfloat/multilingual-e5-small`.
- Embeddings de 384 dimensiones.
- Normalizacion L2.
- Procesamiento por lotes.
- Prefijo `passage:` para fragmentos.
- Prefijo `query:` para consultas.
- Inferencia optimizada y cache del modelo.

### Almacenamiento y recuperacion vectorial

- Persistencia local mediante ChromaDB.
- Coleccion vectorial `documind_chunks`.
- Distancia coseno para comparar embeddings.
- Almacenamiento de texto, vectores e identificadores.
- Conservacion de metadatos de archivo y pagina.
- Insercion mediante identificadores unicos.
- Busqueda semantica con limite configurable de resultados.
- Filtro de busqueda por nombre de archivo.
- Calculo de puntuaciones de similitud coseno.
- Filtrado por umbral minimo de similitud.
- Ordenamiento por relevancia semantica.

## Arquitectura

1. El usuario carga un PDF.
2. DocuMind valida y extrae su contenido.
3. El texto se divide en fragmentos.
4. El modelo multilingue genera un embedding por fragmento.
5. ChromaDB almacena los vectores, los textos y sus metadatos.
6. Una consulta se convierte en un embedding.
7. ChromaDB recupera los fragmentos mas similares.

## Endpoints

| Metodo | Endpoint | Descripcion |
|---|---|---|
| GET | `/` | Ruta principal |
| GET | `/api/health` | Estado del servicio |
| POST | `/api/documents` | Procesamiento de PDF |
| POST | `/api/documents/chunks` | Fragmentacion de PDF |
| POST | `/api/documents/index` | Procesamiento, embeddings e indexacion |
| POST | `/api/search` | Busqueda semantica |

### Ejemplo de busqueda

Solicitud a `POST /api/search`:

```json
{
  "query": "How does machine learning work?",
  "top_k": 5,
  "min_similarity": 0.6
}

El parametro `min_similarity` establece la similitud minima
aceptada para devolver un fragmento. Admite valores entre -1 y 1.

Su valor predeterminado es -1.0, lo que desactiva el filtrado
por umbral y conserva el comportamiento anterior.

Cada resultado incluye su distancia coseno y su puntuacion
de similitud, calculada como `1 - distance`.
## Persistencia

ChromaDB utiliza almacenamiento local en:

`data/chroma/`

Los vectores y fragmentos permanecen disponibles despues
de reiniciar la aplicacion.

La carpeta `data/` esta excluida de Git. Los archivos PDF
originales no se conservan como archivos almacenados por
el servicio de indexacion.

## Instalacion

Clonar el repositorio:

```powershell
git clone <URL_DEL_REPOSITORIO>
cd DocuMind
```

Crear el entorno virtual:

```powershell
python -m venv .venv
```

Activarlo:

```powershell
.\.venv\Scripts\Activate.ps1
```

Actualizar pip e instalar dependencias:

```powershell
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Crear la configuracion local:

```powershell
Copy-Item .env.example .env
```

## Ejecucion

```powershell
python -m uvicorn app.main:app --reload
```

Servidor local:

`http://127.0.0.1:8000`

Documentacion interactiva:

`http://127.0.0.1:8000/docs`

## Configuracion

Las principales variables configurables son:

| Variable | Valor predeterminado |
|---|---|
| APP_VERSION | 0.6.0 |
| TOKENIZER_MODEL | intfloat/multilingual-e5-small |
| CHUNK_SIZE | 300 |
| CHUNK_OVERLAP | 50 |
| VECTOR_STORE_PATH | data/chroma |
| VECTOR_COLLECTION_NAME | documind_chunks |

## Pruebas

Ejecutar toda la suite:

```powershell
python -m pytest -q
```

Verificar dependencias:

```powershell
python -m pip check
```

## Limitaciones actuales

- No se ha implementado OCR para documentos escaneados.
- Los archivos PDF originales no se almacenan permanentemente.
- La busqueda recupera fragmentos, pero todavia no genera respuestas.
- No se ha integrado un modelo de lenguaje (LLM).
- Todavia no existe un pipeline RAG completo.
- No se ha desarrollado una interfaz web.
- La recuperacion depende de los documentos previamente indexados.

## Roadmap

- [x] Fase 1: Configuracion del proyecto.
- [x] Fase 2: Procesamiento de documentos PDF.
- [x] Fase 3: Chunking y tokenizacion.
- [x] Fase 4: Generacion de embeddings.
- [x] Fase 5: Indexacion vectorial y busqueda semantica.
- [x] Fase 6: Recuperacion semantica avanzada.
- [ ] Fase 7: Integracion del LLM.
- [ ] Fase 8: Pipeline RAG y referencias.
- [ ] Fase 9: Interfaz web.
- [ ] Fase 10: Seguridad y evaluacion.
- [ ] Fase 11: Dockerizacion y documentacion.

## Estado del proyecto

DocuMind 0.6.0 cuenta con procesamiento de documentos PDF,
generacion de embeddings multilingues, almacenamiento vectorial
persistente y recuperacion semantica avanzada con puntuaciones
de similitud y filtrado por relevancia.

El proyecto continua en desarrollo hacia un sistema RAG completo.