# DocuMind

Asistente inteligente de preguntas y respuestas sobre documentos PDF
mediante una arquitectura RAG (Retrieval-Augmented Generation).

## Objetivo

Permitir que los usuarios carguen documentos PDF y realicen
consultas sobre su contenido, obteniendo respuestas fundamentadas
y referencias verificables.

## Tecnologías

- Python
- FastAPI
- Uvicorn
- Pydantic
- Pytest

## Arquitectura

El proyecto utiliza una arquitectura modular que separa
el procesamiento de documentos, la recuperación de información,
la generación de respuestas y la interfaz de usuario.

## Estado del proyecto

Fase 1: Configuración inicial del backend.

## Ejecución

Instalar dependencias:

    python -m pip install -r requirements.txt

Iniciar servidor:

    python -m uvicorn app.main:app --reload

## Pruebas

    python -m pytest -v

## Autor

[Tu nombre]