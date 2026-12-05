FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir pdm==2.22.3
COPY pyproject.toml ./
COPY src ./src
RUN pdm install --prod --no-lock --no-editable
RUN useradd -r app && chown -R app /app
USER app
EXPOSE 8002
HEALTHCHECK --interval=10s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8002/sante')"
CMD ["pdm", "run", "uvicorn", "collecteurs.api:app", "--host", "0.0.0.0", "--port", "8002"]
