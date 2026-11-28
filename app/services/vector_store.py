
from pathlib import Path
import math

import chromadb

from app.models.chunk import Chunk
from app.models.embedding import EmbeddedDocument


EMBEDDING_DIMENSIONS = 384


class VectorStore:

    def __init__(
        self,
        persist_directory: str,
        collection_name: str
    ):

        directory = Path(persist_directory)
        directory.mkdir(parents=True, exist_ok=True)

        self.client = chromadb.PersistentClient(
            path=str(directory)
        )

        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"hnsw:space": "cosine"}
        )

    def upsert_chunks(
        self,
        chunks: list[Chunk],
        embedded_document: EmbeddedDocument
    ) -> int:

        if not chunks:
            raise ValueError("No hay fragmentos para almacenar.")

        embedded_by_id = {
            embedding.chunk_id: embedding
            for embedding in embedded_document.embeddings
        }

        if len(embedded_by_id) != len(chunks):
            raise ValueError(
                "La cantidad de embeddings no coincide con los chunks."
            )

        if set(embedded_by_id) != {
            chunk.chunk_id for chunk in chunks
        }:
            raise ValueError(
                "Los identificadores de chunks y embeddings no coinciden."
            )

        self.collection.upsert(
            ids=[chunk.chunk_id for chunk in chunks],
            documents=[chunk.text for chunk in chunks],
            embeddings=[
                embedded_by_id[chunk.chunk_id].vector
                for chunk in chunks
            ],
            metadatas=[
                {
                    "filename": chunk.filename,
                    "page_number": chunk.page_number,
                    "chunk_index": chunk.chunk_index,
                    "model_name": embedded_by_id[
                        chunk.chunk_id
                    ].model_name
                }
                for chunk in chunks
            ]
        )

        return len(chunks)

    def search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
        filename: str | None = None,
        min_similarity: float = -1.0
    ) -> list[dict]:

        if len(query_embedding) != EMBEDDING_DIMENSIONS:
            raise ValueError(
                "La consulta debe tener 384 dimensiones."
            )

        if not all(math.isfinite(value) for value in query_embedding):
            raise ValueError(
                "El embedding contiene valores no finitos."
            )

        if top_k < 1:
            raise ValueError("top_k debe ser positivo.")

        if not -1.0 <= min_similarity <= 1.0:
            raise ValueError(
                "min_similarity debe estar entre -1 y 1."
            )

        if self.collection.count() == 0:
            return []

        filters = (
            {"filename": filename}
            if filename
            else None
        )

        response = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
            where=filters,
            include=[
                "documents",
                "metadatas",
                "distances"
            ]
        )

        ids = response["ids"][0]
        documents = response["documents"][0]
        metadatas = response["metadatas"][0]
        distances = response["distances"][0]

        results = []

        for chunk_id, document, metadata, distance in zip(
            ids,
            documents,
            metadatas,
            distances
        ):

            distance = float(distance)
            similarity = 1.0 - distance

            if similarity < min_similarity:
                continue

            results.append({
                "chunk_id": chunk_id,
                "text": document,
                "filename": metadata["filename"],
                "page_number": metadata["page_number"],
                "chunk_index": metadata["chunk_index"],
                "distance": distance,
                "similarity": similarity
            })

        return results

    def count(self) -> int:

        return self.collection.count()

    def close(self) -> None:
        """Release ChromaDB resources and persistent file handles."""
        self.client.close()
