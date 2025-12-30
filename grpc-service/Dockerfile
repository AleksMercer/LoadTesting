FROM python:3.11-slim AS base

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app/proto ./proto
RUN python -m grpc_tools.protoc \
    -I=proto \
    --python_out=. \
    --grpc_python_out=. \
    proto/glossary.proto
COPY app/*.py ./
EXPOSE 50051
CMD ["python", "server.py"]
