# MySQL Benchmark System - Truly Agnostic CSV Loader

A complete, **truly agnostic** benchmarking system for MySQL that automatically handles ANY CSV file format without manual schema configuration.

## 🎯 Key Feature: Zero Configuration CSV Loading

**Just drop in any CSV file and go!** The system automatically:
- Detects column types (INT, DECIMAL, VARCHAR, TEXT, DATETIME, etc.)
- Sanitizes column names to be MySQL-compliant
- Creates optimized table schema
- Loads all data
- Starts monitoring

No manual schema editing required!

## 📋 Overview

This system provides:
- **MySQL Database Container**: Automatically configured from ANY CSV file
- **Dynamic CSV Loader**: Python-based intelligent type detection
- **Metrics Exporter**: Real-time performance monitoring
- **Prometheus**: Time-series metrics storage
- **Grafana**: Beautiful visualization dashboards

## 🏗️ Architecture

```
Your CSV File (ANY format!)
        ↓
    Dynamic Schema Detection
        ↓
    MySQL Database (localhost:3306)
        ↓
    Your Local Application
        ↓
    Metrics Exporter
        ↓
    Prometheus → Grafana
```

## 🚀 Quick Start

### 1. Replace the CSV File

Simply replace `init-db/data.csv` with your own CSV file. Examples that work:
- House rent data with 12+ columns
- Pokemon stats with various data types
- Salary data with decimals
- Liver patient data with medical metrics
- **ANY other CSV with headers!**

### 2. Start the System

```bash
docker-compose up -d
```

### 3. Watch It Work

```bash
# See the CSV loader in action
docker-compose logs csv-loader

# Output will show:
# ✓ Detected columns and types
# ✓ Created table with N columns
# ✓ Loaded X rows
```

### 4. Connect Your Application

```python
import pymysql

conn = pymysql.connect(
    host='localhost',
    port=3306,
    user='root',
    password='rootpassword',
    database='benchmark_db'
)

# Your table is always named 'benchmark_data'
cursor = conn.cursor()
cursor.execute("SELECT * FROM benchmark_data LIMIT 10")
```

## 🎨 Type Detection Examples

The system intelligently detects types:

| CSV Value Examples | Detected MySQL Type |
|-------------------|---------------------|
| 1, 2, 3, 100 | TINYINT/INT (optimized by range) |
| 10.50, 25.99, 100.00 | DECIMAL(10,2) |
| 3.14159265359 | DECIMAL(20,10) (high precision) |
| true, false, yes, no | BOOLEAN |
| 2022-05-18 | DATE |
| 2022-05-18 10:30:00 | DATETIME |
| Short text | VARCHAR(100) |
| Long paragraphs | TEXT |

## 📁 Real-World Examples

### Example 1: House Rent Data
```csv
Posted On,BHK,Rent,Size,Floor,Area Type,Area Locality,City
2022-05-18,2,10000,1100,Ground out of 2,Super Area,Phool Bagan,Kolkata
```

**Automatically becomes:**
- `posted_on` → DATE
- `bhk` → TINYINT
- `rent` → INT
- `size` → INT
- `floor` → VARCHAR(100)
- `area_type` → VARCHAR(100)
- `area_locality` → VARCHAR(255)
- `city` → VARCHAR(100)

### Example 2: Pokemon Stats
```csv
#,Name,Type 1,Type 2,HP,Attack,Defense,Sp. Atk,Sp. Def,Speed,Generation,Legendary
1,Bulbasaur,Grass,Poison,45,49,49,65,65,45,1,False
```

**Automatically becomes:**
- `col_#` → TINYINT (sanitized from '#')
- `name` → VARCHAR(100)
- `type_1` → VARCHAR(100) (sanitized from 'Type 1')
- `type_2` → VARCHAR(100)
- `hp`, `attack`, etc. → TINYINT (optimized)
- `generation` → TINYINT
- `legendary` → BOOLEAN

### Example 3: Salary Data
```csv
Position,Level,Salary
Business Analyst,1,45000.00
Junior Consultant,2,50000.50
Senior Consultant,3,60000.75
```

**Automatically becomes:**
- `position` → VARCHAR(100)
- `level` → TINYINT
- `salary` → DECIMAL(10,2)

## 🔧 Services & Ports

- **MySQL Database**: `localhost:3306`
- **Grafana Dashboard**: `http://localhost:3000` (admin/admin)
- **Prometheus**: `http://localhost:9090`
- **Raw Metrics**: `http://localhost:8000/metrics`

## 📊 Metrics Tracked

- **Connections**: Active, total, aborted
- **Performance**: Queries per second, slow queries
- **Cache**: InnoDB buffer pool hit rate
- **Network**: Bytes sent/received
- **Locks**: Table locks waited

## 🎯 Usage Examples

### Python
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
cursor.execute("DESCRIBE benchmark_data")  # See the auto-generated schema
cursor.execute("SELECT * FROM benchmark_data LIMIT 10")
```

### Node.js
```javascript
const mysql = require('mysql2/promise');

const connection = await mysql.createConnection({
  host: 'localhost',
  port: 3306,
  user: 'root',
  password: 'rootpassword',
  database: 'benchmark_db'
});

const [rows] = await connection.execute('SELECT * FROM benchmark_data');
console.log(rows);
```

### Java
```java
String url = "jdbc:mysql://localhost:3306/benchmark_db";
Connection conn = DriverManager.getConnection(url, "root", "rootpassword");
ResultSet rs = stmt.executeQuery("SELECT * FROM benchmark_data");
```

## 🔄 Changing the CSV

Want to use a different dataset?

```bash
# 1. Stop the system
docker-compose down -v

# 2. Replace the CSV file
cp /path/to/your/dataset.csv init-db/data.csv

# 3. Restart (it will detect the new schema automatically!)
docker-compose up -d
```

## 🛠️ Advanced Configuration

### Change Table Name
Edit `docker-compose.yml`:
```yaml
csv-loader:
  environment:
    TABLE_NAME: my_custom_table  # Default: benchmark_data
```

### Change Database Name
Edit `docker-compose.yml`:
```yaml
database:
  environment:
    MYSQL_DATABASE: my_db  # Default: benchmark_db

csv-loader:
  environment:
    DB_NAME: my_db
```

### Adjust Type Detection Sample Size
Edit `init-db/load_csv.py`:
```python
schema, column_mapping = analyze_csv(csv_path, sample_size=1000)  # Default: 100
```

## 📂 File Structure

```
mysql-benchmark-system/
├── docker-compose.yml          # Main orchestration
├── init-db/                    # CSV Loading
│   ├── Dockerfile             # Loader container
│   ├── load_csv.py           # Smart type detection & loading
│   ├── init.sh               # Initialization script
│   └── data.csv              # YOUR CSV FILE HERE!
├── metrics-collector/         # Performance monitoring
│   ├── Dockerfile
│   ├── exporter.py
│   ├── config.py
│   └── requirements.txt
├── prometheus.yml            # Metrics configuration
└── grafana/                  # Visualization
    ├── dashboards/
    └── datasources/
```

## 🐛 Troubleshooting

**CSV not loading?**
```bash
# Check the loader logs
docker-compose logs csv-loader

# Common issues:
# - CSV encoding (must be UTF-8)
# - Missing headers row
# - Inconsistent column counts
```

**Can't connect to MySQL?**
```bash
# Ensure database is ready
docker-compose ps

# Wait for "healthy" status
docker-compose logs database
```

**Want to reload CSV?**
```bash
# Full reset
docker-compose down -v
docker-compose up -d
```

## 🎓 How It Works

### Type Detection Algorithm

1. **Read sample rows** (default: 100 rows)
2. **For each column**:
   - Try INTEGER detection (check if all values are whole numbers)
   - Try DECIMAL detection (check for floating point)
   - Try BOOLEAN detection (true/false/yes/no/1/0)
   - Try DATE/DATETIME detection (look for date patterns)
   - Fall back to VARCHAR or TEXT based on length
3. **Optimize types** (use TINYINT instead of BIGINT when possible)
4. **Sanitize names** (spaces → underscores, remove special chars)

### Column Name Sanitization

- **Spaces** → underscores (`"Area Type"` → `area_type`)
- **Special chars** → underscores (`"Sp. Atk"` → `sp__atk`)
- **Leading numbers** → prefix (`"#"` → `col_#`)
- **Reserved words** → suffix (`"index"` → `index_col`)

## 📚 Compatible with

This system works with datasets from:
- Kaggle
- UCI Machine Learning Repository
- Government open data portals
- Your own data exports
- **Any CSV file with headers!**

## 🚦 Performance Tips

1. **Indexing**: The system auto-creates `id` as primary key. Add more indexes via:
   ```sql
   ALTER TABLE benchmark_data ADD INDEX idx_column (column_name);
   ```

2. **Large files**: For CSVs > 1M rows, consider:
   - Increasing batch size in `load_csv.py`
   - Adjusting MySQL memory settings
   - Using CSV chunks

3. **Type optimization**: Review detected types:
   ```sql
   DESCRIBE benchmark_data;
   ```

## 📄 License

Open source benchmarking tool template. Customize for your needs!

## 🆘 Support

Issues? Check:
1. `docker-compose logs` for all services
2. `docker-compose logs csv-loader` for loading issues
3. Ensure ports 3306, 3000, 8000, 9090 are free
4. CSV file encoding is UTF-8

## ⭐ What Makes This Special?

Unlike other benchmarking tools that require:
- ❌ Manual schema files
- ❌ Type specifications
- ❌ Column definitions
- ❌ Complex configuration

This system:
- ✅ Automatically detects everything
- ✅ Works with ANY CSV format
- ✅ Zero configuration needed
- ✅ Just drop and go!

**Perfect for testing ORMs, query performance, connection pooling, and more across diverse datasets!**
