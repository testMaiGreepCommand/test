FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt /app
RUN pip install -r requirements.txt --no-cache-dir

COPY src/ .

EXPOSE 8501

ENTRYPOINT ["streamlit", "run", "main.py"]
CMD ["--server.port", "8501"]
