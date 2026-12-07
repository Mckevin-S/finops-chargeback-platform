FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir --no-deps --only-binary :all: --require-hashes -r requirements.txt
COPY src ./src
ENV PYTHONPATH=/app/src
RUN useradd -r app
USER app
EXPOSE 8002
HEALTHCHECK --interval=10s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8002/sante')"
CMD ["uvicorn", "collecteurs.api:app", "--host", "0.0.0.0", "--port", "8002"]
