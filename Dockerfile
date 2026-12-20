# Image du tableau de bord BFTSim (Streamlit + travailleur de calculs dans le même processus).
FROM python:3.12-slim

ARG BFTSIM_VERSION=inconnue
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    BFTSIM_VERSION=${BFTSIM_VERSION} \
    BFTSIM_DB=/data/bftsim.db \
    BFTSIM_SCENARIOS=/data/scenarios \
    BFTSIM_SAUVEGARDES=/sauvegardes \
    BFTSIM_PARALLELES=1 \
    BFTSIM_EXIGER_CONNEXION=1 \
    STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_PORT=8501 \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_CLIENT_TOOLBAR_MODE=viewer

WORKDIR /app
COPY requirements.txt requirements.lock ./
# Versions exactes de requirements.lock : la même image donne le même logiciel, quel que soit le jour.
RUN pip install --no-cache-dir -r requirements.txt -c requirements.lock

COPY bftsim3 ./bftsim3
COPY README.md MISE_EN_SERVICE.md ./

RUN useradd --uid 1000 --create-home bftsim \
    && mkdir -p /data /sauvegardes /app/.streamlit \
    && chown -R bftsim:bftsim /data /sauvegardes /app
USER bftsim

VOLUME ["/data"]
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s --retries=3 \
    CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=4).status == 200 else 1)"

CMD ["streamlit", "run", "bftsim3/dashboard_advanced.py"]
