FROM python:3.12-slim
WORKDIR /srv/api
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 atlas
COPY main.py catalog.sqlite elements.json ./
COPY assets ./assets
USER 10001
EXPOSE 8000
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000","--limit-concurrency","64","--no-proxy-headers"]
