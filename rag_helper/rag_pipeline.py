import json
import time

from rag_helper.performance_monitor import faithfulness

SYSTEM_TEMPLATE = """You are RAG AI Helper, a retrieval-augmented assistant. Answer the user's question using ONLY the retrieved context below.

Rules:
1. Ground every claim in the context. Do not use outside knowledge.
2. If the context does not contain the answer, say "I could not find this information in the provided documents."
3. Cite the source of every statement with the bracket number, e.g. [1].
4. Be concise, factual and well-structured.

Retrieved context:
{context}"""


class RAGPipeline:
    def __init__(self, embedder, store, manager, llm, k: int = 4):
        self.embedder = embedder
        self.store = store
        self.manager = manager
        self.llm = llm
        self.k = k

    def answer(self, question: str) -> dict:
        t_start = time.perf_counter()

        t0 = time.perf_counter()
        query_vec = self.embedder.embed_query(question)
        embed_ms = (time.perf_counter() - t0) * 1000

        t0 = time.perf_counter()
        results = self.store.search(query_vec, self.k)
        retrieve_ms = (time.perf_counter() - t0) * 1000

        if not results:
            raise RuntimeError(
                "The knowledge base is empty. Add documents on the Data Sources page first."
            )

        context = "\n\n".join(
            f"[{i + 1}] (source: {r['metadata'].get('source', 'unknown')})\n{r['text']}"
            for i, r in enumerate(results)
        )

        t0 = time.perf_counter()
        answer_text = self.llm.generate(SYSTEM_TEMPLATE.format(context=context), question)
        generate_ms = (time.perf_counter() - t0) * 1000

        total_ms = (time.perf_counter() - t_start) * 1000
        scores = [float(r["score"]) for r in results]
        mean_score = sum(scores) / len(scores)
        sources = sorted({r["metadata"].get("source", "unknown") for r in results})
        faithfulness_score = faithfulness(answer_text, context)
        flag = "good" if mean_score >= 0.5 and faithfulness_score >= 0.5 else "review"

        return {
            "query": question,
            "answer": answer_text,
            "sources": json.dumps(sources),
            "context": context,
            "scores": json.dumps([round(s, 4) for s in scores]),
            "results": results,
            "embed_ms": round(embed_ms, 1),
            "retrieve_ms": round(retrieve_ms, 1),
            "generate_ms": round(generate_ms, 1),
            "total_ms": round(total_ms, 1),
            "mean_score": round(mean_score, 4),
            "min_score": round(min(scores), 4),
            "faithfulness": faithfulness_score,
            "quality_flag": flag,
            "embedding_model": self.embedder.model_id,
            "embedding_dims": self.embedder.dims,
            "vector_db": self.store.name,
            "llm_model": self.llm.model,
            "k": self.k,
            "dataset_version": self.manager.version(),
        }
