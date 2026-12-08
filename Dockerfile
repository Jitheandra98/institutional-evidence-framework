FROM python:3.11-slim
WORKDIR /app
COPY requirements-rag.txt .
RUN pip install --no-cache-dir -r requirements-rag.txt
COPY rag rag
# The evidence base is private (it quotes copyrighted books): mount it at run time.
#   docker run -p 8000:8000 -v /path/to/kb:/app/kb ief-rag
ENV IEF_KB=/app/kb/evidence.jsonl
EXPOSE 8000
CMD ["uvicorn", "rag.api:app", "--host", "0.0.0.0", "--port", "8000"]
