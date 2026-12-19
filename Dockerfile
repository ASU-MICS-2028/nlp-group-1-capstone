# The live app on the class Coolify server (asumics-apps); see README "Run the artefact".
# The speeches (CC BY-NC-ND), the index, the pledges and the voice model are never in the image: they are in the
# server folder mounted at /app/data. Keys come from Coolify's environment variables.
FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.11 /uv /bin/
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/*
WORKDIR /app
ENV HF_HOME=/opt/hf UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project --no-cache
ENV PATH=/app/.venv/bin:$PATH
# the reranker (90 MB, decision 0012) is public, so it is baked in and a restart needs no download
RUN python -c "from sentence_transformers import CrossEncoder; CrossEncoder('cross-encoder/ms-marco-MiniLM-L-6-v2')"
ENV HF_HUB_OFFLINE=1 TOKENIZERS_PARALLELISM=false PORT=8501
COPY . .
RUN useradd --uid 1000 app && mkdir -p data && chown app data
USER app
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s CMD curl -fs http://127.0.0.1:$PORT/_stcore/health
CMD ["sh", "-c", "exec streamlit run app/streamlit_app.py --server.address 0.0.0.0 --server.port $PORT --server.headless true --browser.gatherUsageStats false"]
