import os
import re

import pandas as pd
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

from rag_helper import knowledge_base as kb
from rag_helper.config import UPLOAD_DIR
from rag_helper.data_source_manager import DataSourceManager
from rag_helper.document_loader import load_bytes
from rag_helper.embedding_engine import HF_REGISTRY, Embedder
from rag_helper.llm_engine import GROQ_MODELS, LLMEngine
from rag_helper.rag_pipeline import RAGPipeline
from rag_helper.theme import brand, inject_theme
from rag_helper.utils import slugify
from rag_helper.vector_store import create_store

load_dotenv()
st.set_page_config(page_title="RAG AI Helper", layout="wide")
inject_theme()

USER_AVATAR = "👤"
AI_AVATAR = "🤖"


@st.cache_resource(show_spinner=False)
def load_embedder(model_id: str, api_key: str):
    return Embedder(model_id, api_key)


def sidebar_config() -> dict:
    with st.sidebar:
        st.header("API Key")
        groq_key = st.text_input(
            "Groq API Key",
            type="password",
            value=os.getenv("GROQ_API_KEY", "") or st.secrets.get("GROQ_API_KEY", ""),
            key="cfg_groq_key",
            help="Get one at console.groq.com",
        )

        st.divider()
        st.header("Models")
        embed_model = st.selectbox(
            "Embedding model (HuggingFace, local)",
            [m["id"] for m in HF_REGISTRY],
            key="cfg_embed_model",
        )
        dims = next(m for m in HF_REGISTRY if m["id"] == embed_model)["dims"]

        llm_model = st.selectbox("LLM model (Groq)", GROQ_MODELS, key="cfg_llm_model")
        temperature = st.slider("Temperature", 0.0, 1.0, 0.2, 0.05, key="cfg_temp")

        st.divider()
        st.header("Retrieval")
        k = st.slider("Top-K chunks", 1, 10, 4, key="cfg_k")
        chunk_size = st.slider("Chunk size (chars)", 300, 2000, 1000, step=100, key="cfg_chunk_size")
        chunk_overlap = st.slider("Chunk overlap (chars)", 0, 400, 200, step=50, key="cfg_chunk_overlap")

        return {
            "groq_key": groq_key,
            "embed_model": embed_model,
            "dims": dims,
            "store_type": "Chroma",
            "model_slug": slugify(embed_model),
            "llm_provider": "Groq",
            "llm_model": llm_model,
            "temperature": temperature,
            "k": k,
            "chunk_size": chunk_size,
            "chunk_overlap": chunk_overlap,
            "embed_api_key": "",
            "llm_api_key": groq_key,
        }


def build_components(cfg: dict):
    try:
        store = create_store(cfg["model_slug"], cfg["dims"])
    except ImportError as exc:
        st.error(f"Vector DB package missing: {exc}")
        st.stop()
    with st.spinner("Loading embedding model (first run downloads it)..."):
        embedder = load_embedder(cfg["embed_model"], cfg["embed_api_key"])
    manager = DataSourceManager(embedder, store, cfg["chunk_size"], cfg["chunk_overlap"])
    llm = LLMEngine(cfg["llm_provider"], cfg["llm_model"], cfg["llm_api_key"], cfg["temperature"])
    pipeline = RAGPipeline(embedder, store, manager, llm, k=cfg["k"])
    return store, embedder, manager, llm, pipeline


def chat_page(store, pipeline, cfg):
    brand()
    sources = store.list_sources()
    if not sources:
        st.info("The knowledge base is empty. Add PDF, TXT, DOCX files or a website URL on the Data Sources page.")

    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "pending_record" not in st.session_state:
        st.session_state.pending_record = None

    for msg in st.session_state.messages:
        avatar = USER_AVATAR if msg["role"] == "user" else AI_AVATAR
        with st.chat_message(msg["role"], avatar=avatar):
            _render_answer(msg["content"])

    prompt = st.chat_input(
        "Ask a question about your documents",
        disabled=not cfg["llm_api_key"],
    )
    if prompt is None:
        if not cfg["llm_api_key"]:
            st.warning("Enter your Groq API key in the sidebar to enable chat.")
        return

    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar=USER_AVATAR):
        _render_answer(prompt)

    with st.chat_message("assistant", avatar=AI_AVATAR):
        if not sources:
            st.write("The knowledge base is empty. Add documents on the Data Sources page first.")
            st.session_state.messages.append(
                {"role": "assistant", "content": "The knowledge base is empty. Add documents on the Data Sources page first."}
            )
            return
        with st.spinner("Retrieving context and generating answer..."):
            try:
                record = pipeline.answer(prompt)
            except Exception as exc:
                st.error(str(exc))
                st.session_state.messages.append({"role": "assistant", "content": f"Error: {exc}"})
                return
        record_id = kb.save_query(record)
        record["id"] = record_id
        _render_answer(record["answer"])
        st.session_state.messages.append({"role": "assistant", "content": record["answer"]})


def _render_answer(answer: str):
    clean = re.sub(r"\s*\[\d+(?:[,\-]\s*\d+)*\]", "", answer)
    clean = re.sub(r"\s{2,}", " ", clean).strip()
    st.write(clean)


def data_sources_page(manager):
    st.title("Data Sources")

    st.header("Add documents")

    # Initialize a counter to control the uploader's key
    if "uploader_key" not in st.session_state:
        st.session_state["uploader_key"] = 0

    uploads = st.file_uploader(
        "Upload PDF, TXT or DOCX files",
        type=["pdf", "txt", "docx"],
        accept_multiple_files=True,
        key=f"doc_uploader_{st.session_state['uploader_key']}",
    )

    if uploads and st.button(f"Index {len(uploads)} file(s)", use_container_width=True):
        failed = []
        for up in uploads:
            try:
                with st.spinner(f"Indexing {up.name}..."):
                    result = manager.ingest_file(up.name, up.getvalue())
                st.success(f"Indexed {result['source']}: {result['chunks']} chunks ({result['chars']} chars)")
            except Exception as exc:
                st.error(f"{up.name}: {exc}")
                failed.append(up.name)

        # Reset the uploader by bumping the key — this clears it completely
        st.session_state["uploader_key"] += 1
        st.rerun()

    st.header("Active documents")
    sources = manager.active_sources()
    if not sources:
        st.info("No documents indexed yet.")
        return

    st.dataframe(
        pd.DataFrame(sources).rename(columns={"source": "Source", "chunks": "Chunks"}),
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("**Delete individual documents** (removes the file and its vectors from the DB)")
    for s in sources:
        c1, c2, c3 = st.columns([4, 1, 1])
        c1.write(s["source"])
        c2.write(f"{s['chunks']} chunks")
        if c3.button("Delete", key=f"ds_del_{s['source']}"):
            removed = manager.delete(s["source"])
            st.toast(f"Deleted {s['source']} ({removed} chunks removed from vector DB)")
            st.rerun()

    st.markdown("**Bulk delete**")
    names = [s["source"] for s in sources]
    to_delete = st.multiselect("Select sources to remove from the knowledge base", names)
    if st.button("Delete selected from knowledge base", disabled=not to_delete):
        for name in to_delete:
            removed = manager.delete(name)
            st.toast(f"Deleted {name} ({removed} chunks removed from vector DB)")
        st.rerun()

    st.divider()
    st.markdown("**Danger zone**")
    confirm = st.checkbox("I understand this removes every document and its vectors")
    if st.button("Clear entire vector store", disabled=not confirm):
        removed = manager.clear_all()
        st.success(f"Cleared {removed} chunks.")
        st.rerun()


def knowledge_base_page(manager):
    st.title("Knowledge Base")

    st.header("Documents in the knowledge base")
    sources = manager.active_sources()
    if sources:
        for s in sources:
            c1, c2, c3 = st.columns([4, 1, 1])
            c1.write(s["source"])
            c2.write(f"{s['chunks']} chunks")
            if c3.button("Delete", key=f"kb_file_{s['source']}"):
                removed = manager.delete(s["source"])
                st.toast(f"Deleted {s['source']} ({removed} chunks removed from vector DB)")
                st.rerun()
    else:
        st.info("No documents indexed yet. Add files on the Data Sources page.")

    records = kb.get_queries()
    if not records:
        st.info("No queries yet. Ask questions on the Chat page.")
        return

    df = pd.DataFrame(records)
    df_display = df[
        ["id", "ts", "query", "answer", "sources", "total_ms", "mean_score", "faithfulness", "quality_flag", "dataset_version"]
    ].copy()
    df_display["answer"] = df_display["answer"].str[:120]
    df_display["query"] = df_display["query"].str[:80]
    df_display["ts"] = pd.to_datetime(df_display["ts"], errors="coerce").dt.strftime("%Y-%m-%d %H:%M:%S")
    df_display.rename(
        columns={
            "id": "ID", "ts": "Time (UTC)", "query": "Query", "answer": "Answer",
            "sources": "Sources", "total_ms": "Total (ms)", "mean_score": "Mean score",
            "faithfulness": "Faithfulness", "quality_flag": "Flag", "dataset_version": "Version",
        },
        inplace=True,
    )
    st.dataframe(df_display, use_container_width=True, hide_index=True)

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button(
        "Export all records to CSV", csv, file_name="rag_knowledge_base.csv", mime="text/csv"
    )

    st.header("Inspect a record")
    options = {
        f"[{r['id']}] {r['ts']} | {r['query'][:70]}": r for r in records
    }
    chosen = st.selectbox("Select a query", list(options.keys()))
    rec = options[chosen]
    st.markdown(f"**Answer:**\n\n{rec['answer']}")
    st.markdown(f"**Sources:** {rec['sources']}")
    st.markdown(f"**Scores:** {rec['scores']}")
    with st.expander("Full retrieved context"):
        st.text(rec["context"])

    if st.button("Clear all history"):
        removed = kb.clear_queries()
        st.success(f"Deleted {removed} records.")
        st.rerun()

    st.header("Delete individual records")
    for r in records:
        c1, c2, c3 = st.columns([1, 6, 1])
        c1.write(f"[{r['id']}]")
        c2.write(f"{r['ts']} | {r['query'][:80]}")
        if c3.button("Delete", key=f"kb_rec_{r['id']}"):
            kb.delete_query(r["id"])
            st.toast(f"Deleted record #{r['id']}")
            st.rerun()


def dashboard_page():
    st.title("Performance Dashboard")
    records = kb.get_queries()
    events = kb.get_events()
    if not records:
        st.info("No performance data yet. Ask questions on the Chat page first.")
        return

    df = pd.DataFrame(records)
    df = df.sort_values("id").reset_index(drop=True)

    kpi = {
        "Queries": df.shape[0],
        "Avg total latency (ms)": round(df["total_ms"].mean(), 1),
        "Avg retrieval score": round(df["mean_score"].mean(), 3),
        "Avg faithfulness": round(df["faithfulness"].mean(), 3),
        "Hallucination proxy (%)": round(100.0 - 100.0 * df["faithfulness"].mean(), 1),
        "Flagged (review)": int((df["quality_flag"] == "review").sum()),
    }
    cols = st.columns(len(kpi))
    for col, (label, value) in zip(cols, kpi.items()):
        col.metric(label, value)

    st.header("Latency per query")
    fig_latency = px.line(
        df,
        x=df.index,
        y=["embed_ms", "retrieve_ms", "generate_ms", "total_ms"],
        labels={"index": "Query #", "value": "ms", "variable": "Phase"},
        title="Response latency breakdown",
    )
    _add_version_markers(fig_latency, df)
    st.plotly_chart(fig_latency, use_container_width=True)

    st.header("Retrieval and answer quality over time")
    fig_score = px.line(
        df,
        x=df.index,
        y=["mean_score", "faithfulness"],
        labels={"index": "Query #", "value": "Score (0-1)", "variable": "Metric"},
        title="Retrieval score and faithfulness per query",
        range_y=[0, 1.05],
    )
    _add_version_markers(fig_score, df)
    st.plotly_chart(fig_score, use_container_width=True)

    st.header("Before / after data source changes")
    last_per_version = df.sort_values("id").groupby("dataset_version").tail(1)
    version_map = dict(zip(last_per_version["dataset_version"], last_per_version["sources"]))
    grp = (
        df.groupby("dataset_version")
        .agg(
            queries=("id", "count"),
            avg_latency_ms=("total_ms", "mean"),
            avg_retrieval_score=("mean_score", "mean"),
            avg_faithfulness=("faithfulness", "mean"),
        )
        .round(3)
        .reset_index()
    )
    grp["documents"] = grp["dataset_version"].map(version_map)
    st.dataframe(grp, use_container_width=True, hide_index=True)
    fig_versions = px.bar(
        grp.melt(id_vars=["dataset_version", "queries"], value_vars=["avg_latency_ms", "avg_retrieval_score", "avg_faithfulness"]),
        x="dataset_version",
        y="value",
        color="variable",
        barmode="group",
        title="Metrics by dataset version (a version changes whenever files are added or deleted)",
        labels={"value": "", "variable": "Metric"},
    )
    st.plotly_chart(fig_versions, use_container_width=True)

    st.header("Embedding dimension comparison")
    if df["embedding_model"].nunique() > 1:
        emb = (
            df.groupby(["embedding_model", "embedding_dims", "vector_db"])
            .agg(queries=("id", "count"), avg_retrieval_score=("mean_score", "mean"), avg_faithfulness=("faithfulness", "mean"), avg_latency_ms=("total_ms", "mean"))
            .round(3)
            .reset_index()
        )
        st.dataframe(emb, use_container_width=True, hide_index=True)

    st.header("Data source events")
    if events:
        ev_df = pd.DataFrame(events)
        ev_df["details"] = ev_df["details"]
        st.dataframe(
            ev_df[["ts", "event_type", "target", "details", "version"]].rename(
                columns={"ts": "Time (UTC)", "event_type": "Event", "target": "Target", "details": "Details", "version": "Version"}
            ),
            use_container_width=True,
            hide_index=True,
        )
    else:
        st.caption("No add/delete events recorded yet.")

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Export metrics to CSV", csv, file_name="rag_performance_metrics.csv", mime="text/csv")


def _add_version_markers(fig, df):
    changes = df.index[df["dataset_version"].ne(df["dataset_version"].shift())]
    for idx in changes:
        if idx == 0:
            continue
        fig.add_vline(x=idx, line_dash="dot", line_color="orange", opacity=0.5)


def main():
    cfg = sidebar_config()
    store, embedder, manager, llm, pipeline = build_components(cfg)

    page = st.sidebar.radio(
        "Navigation",
        ["Chat", "Data Sources", "Knowledge Base", "Performance Dashboard"],
    )

    if page == "Chat":
        chat_page(store, pipeline, cfg)
    elif page == "Data Sources":
        data_sources_page(manager)
    elif page == "Knowledge Base":
        knowledge_base_page(manager)
    else:
        dashboard_page()


if __name__ == "__main__":
    main()
