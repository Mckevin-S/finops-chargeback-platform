FROM python:3.12-slim
WORKDIR /app
RUN pip install --no-cache-dir pdm==2.22.3
COPY pyproject.toml ./
COPY src ./src
COPY corpus ./corpus
RUN pdm install --prod --no-lock --no-editable
ENV ASSISTANT_CORPUS=/app/corpus
RUN useradd -r app && chown -R app /app
USER app
EXPOSE 8004
CMD ["pdm", "run", "uvicorn", "assistant.api:app", "--host", "0.0.0.0", "--port", "8004"]
