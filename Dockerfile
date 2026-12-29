FROM python:3.12.10-slim
WORKDIR /srv
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
COPY requirements.lock.txt .
RUN pip install --no-cache-dir -r requirements.lock.txt && useradd -m -u 10001 medshield
COPY . .
RUN mkdir -p data reports && chown -R medshield:medshield /srv
USER medshield
EXPOSE 8000 8501
CMD ["python", "-m", "scripts.serve"]
