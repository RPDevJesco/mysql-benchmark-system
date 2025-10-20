FROM python:3.11-slim

RUN apt-get update && apt-get install -y \
    default-mysql-client \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir PyMySQL==1.1.0

WORKDIR /docker-entrypoint-initdb.d

COPY load_csv.py .
COPY init.sh .
COPY data.csv .

RUN chmod +x init.sh

CMD ["./init.sh"]
