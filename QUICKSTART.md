# Quick Start Guide - MySQL Benchmark System

## 🚀 Getting Started in 3 Steps

### Step 1: Replace the CSV
```bash
# Navigate to the extracted folder
cd mysql-benchmark-system

# Replace the sample CSV with YOUR data
cp /path/to/your/dataset.csv init-db/data.csv
```

### Step 2: Start Everything
```bash
docker-compose up -d
```

Wait 30-60 seconds for initialization.

### Step 3: Connect and Test
```python
import pymysql

conn = pymysql.connect(
    host='localhost',
    port=3306,
    user='root',
    password='rootpassword',
    database='benchmark_db'
)

cursor = conn.cursor()

# See what was auto-created
cursor.execute("DESCRIBE benchmark_data")
print(cursor.fetchall())

# Query your data
cursor.execute("SELECT * FROM benchmark_data LIMIT 5")
print(cursor.fetchall())
```

## 📊 View Metrics

Open in your browser:
- **Grafana Dashboard**: http://localhost:3000 (admin/admin)
- **Prometheus**: http://localhost:9090
- **Raw Metrics**: http://localhost:8000/metrics

## 🔄 Switch to Different Dataset

```bash
# Stop everything and clear data
docker-compose down -v

# Replace CSV
cp new-dataset.csv init-db/data.csv

# Restart - new schema auto-detected!
docker-compose up -d
```

## 📝 What Gets Auto-Detected?

| Your CSV Column | Auto-Detected Type |
|----------------|-------------------|
| Whole numbers (1, 2, 100) | INT (optimized) |
| Decimals (10.50, 99.99) | DECIMAL |
| True/False values | BOOLEAN |
| Dates (2022-01-15) | DATE |
| DateTime (2022-01-15 10:30) | DATETIME |
| Short text | VARCHAR |
| Long text | TEXT |

## 🎯 Real Examples

### House Rent Data
```csv
Posted On,BHK,Rent,Size,Floor,Area Type,City
2022-05-18,2,10000,1100,Ground,Super Area,Kolkata
```

**Auto-creates:**
```sql
CREATE TABLE benchmark_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    posted_on DATE,
    bhk TINYINT,
    rent INT,
    size INT,
    floor VARCHAR(100),
    area_type VARCHAR(100),
    city VARCHAR(100),
    created_at TIMESTAMP
);
```

### Pokemon Stats
```csv
#,Name,Type 1,HP,Attack,Defense,Legendary
1,Bulbasaur,Grass,45,49,49,False
```

**Auto-creates:**
```sql
CREATE TABLE benchmark_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    col_# TINYINT,           -- sanitized from '#'
    name VARCHAR(100),
    type_1 VARCHAR(100),     -- sanitized from 'Type 1'
    hp TINYINT,
    attack TINYINT,
    defense TINYINT,
    legendary BOOLEAN,
    created_at TIMESTAMP
);
```

## 🔍 Verify What Was Created

```bash
# Watch the CSV loader work
docker-compose logs csv-loader

# Output shows:
# ✓ Detected columns: name → VARCHAR(100), age → TINYINT
# ✓ Created table 'benchmark_data' with 10 columns
# ✓ Loaded 1000 rows into 'benchmark_data'
```

## 🛠️ Common Commands

```bash
# View all logs
docker-compose logs

# View specific service
docker-compose logs csv-loader
docker-compose logs database
docker-compose logs metrics-exporter

# Stop everything
docker-compose down

# Stop and clear all data (fresh start)
docker-compose down -v

# Restart just the database
docker-compose restart database
```

## 🐛 Troubleshooting

**Problem: CSV not loading**
```bash
docker-compose logs csv-loader
# Check for encoding issues (must be UTF-8)
# Verify CSV has headers
```

**Problem: Can't connect to MySQL**
```bash
# Wait for database to be healthy
docker-compose ps
# Should show "Up (healthy)"
```

**Problem: No data in Grafana**
```bash
# Wait 1-2 minutes for metrics collection
# Check metrics are being collected
curl http://localhost:8000/metrics
```

## 💡 Pro Tips

1. **Test with small CSVs first** - verify it works, then scale up
2. **UTF-8 encoding** - ensure your CSV is UTF-8 encoded
3. **Clean headers** - the system handles most cases, but clean headers work best
4. **View the schema** - Always run `DESCRIBE benchmark_data` to see what was created

## 📚 Use Cases

- **ORM Testing**: Test different ORMs against real data structures
- **Query Optimization**: Benchmark queries across different datasets
- **Connection Pooling**: Test connection behavior under load
- **Data Migration Testing**: Validate data import strategies
- **Performance Profiling**: Compare performance across data types

## 🎓 Advanced: Multiple Tables

Want to load multiple CSVs? Edit `docker-compose.yml`:

```yaml
csv-loader-1:
  build: ./init-db
  environment:
    CSV_PATH: /docker-entrypoint-initdb.d/data1.csv
    TABLE_NAME: table1

csv-loader-2:
  build: ./init-db
  environment:
    CSV_PATH: /docker-entrypoint-initdb.d/data2.csv
    TABLE_NAME: table2
```

## 🎉 That's It!