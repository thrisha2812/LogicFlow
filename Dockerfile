FROM python:3.9-slim

WORKDIR /app

COPY test_code.py .

CMD ["python", "test_code.py"]