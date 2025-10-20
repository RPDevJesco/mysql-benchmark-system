#!/bin/bash
set -e

echo "Waiting for MySQL to be ready..."
until mysql -h"$DB_HOST" -u"$DB_USER" -p"$DB_PASSWORD" --skip-ssl -e "SELECT 1" &> /dev/null
do
    echo "  MySQL is unavailable - sleeping"
    sleep 2
done

echo "MySQL is ready - loading CSV..."
python3 /docker-entrypoint-initdb.d/load_csv.py