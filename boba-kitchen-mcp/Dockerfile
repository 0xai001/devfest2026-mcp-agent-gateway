FROM python:3.12-slim
COPY --from=ghcr.io/astral-sh/uv:0.8.13 /uv /uvx /bin/
WORKDIR /app
COPY pyproject.toml orders_data.py server.py ./
ENV PYTHONUNBUFFERED=1
RUN uv sync --no-dev
EXPOSE 8080
CMD ["uv", "run", "server.py"]
