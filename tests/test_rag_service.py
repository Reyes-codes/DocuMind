
from app.models.chat import ChatResponse
from app.services import rag_service


class FakeVectorStore:

    def __init__(self, results):
        self.results = results

    def search(self, query_embedding, top_k, filename, min_similarity):
        return self.results


def create_result():
    return {
        "chunk_id": "chunk-1",
        "filename": "manual.pdf",
        "page_number": 3,
        "chunk_index": 1,
        "text": "DocuMind permite consultar documentos PDF.",
        "distance": 0.1,
        "similarity": 0.9
    }


def test_answer_question_uses_retrieved_context(monkeypatch):

    store = FakeVectorStore([create_result()])

    monkeypatch.setattr(
        rag_service,
        "embed_query",
        lambda query: [0.1] * 384
    )

    monkeypatch.setattr(
        rag_service,
        "generate_answer",
        lambda prompt: "DocuMind permite consultar PDF. [Fuente 1]"
    )

    response = rag_service.answer_question(
        vector_store=store,
        query="¿Qué permite DocuMind?"
    )

    assert isinstance(response, ChatResponse)
    assert response.total_sources == 1
    assert response.sources[0].filename == "manual.pdf"
    assert response.sources[0].page_number == 3
    assert "[Fuente 1]" in response.answer


def test_answer_question_without_context_does_not_call_gemini(monkeypatch):

    store = FakeVectorStore([])

    monkeypatch.setattr(
        rag_service,
        "embed_query",
        lambda query: [0.1] * 384
    )

    def unexpected_call(prompt):
        raise AssertionError("Gemini no debe ejecutarse sin contexto.")

    monkeypatch.setattr(
        rag_service,
        "generate_answer",
        unexpected_call
    )

    response = rag_service.answer_question(
        vector_store=store,
        query="Pregunta sin documentos."
    )

    assert response.total_sources == 0
    assert response.sources == []
    assert "No encontré información" in response.answer
