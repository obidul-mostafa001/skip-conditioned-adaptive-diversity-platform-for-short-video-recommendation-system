FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 MEDIA_ROOT=/tmp/media PRODUCTION=true
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home drift
COPY app app
COPY alembic alembic
COPY alembic.ini .
COPY starter/index.json starter/portrait.json starter/
USER drift
EXPOSE 8000
CMD ["sh","-ec","python -c 'from app.release import validate; from app.config import get_settings; validate(get_settings())' && python -m alembic upgrade head && python -m app.starter && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
