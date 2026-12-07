FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir --no-deps --only-binary :all: --require-hashes -r requirements.txt
COPY src ./src
ENV PYTHONPATH=/app/src
RUN useradd -r app
USER app
EXPOSE 8001
HEALTHCHECK --interval=10s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8001/sante')"
CMD ["uvicorn", "billing.api:app", "--host", "0.0.0.0", "--port", "8001"]
