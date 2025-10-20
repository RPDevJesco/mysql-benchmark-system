# MySQL Benchmark System Architecture

## System Flow Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                     YOUR CSV FILE (Any Format!)                  │
│  House_rent.csv / Pokemon.csv / Position_Salaries.csv / etc.    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             │ 1. Analyze Headers & Sample Data
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│              CSV Loader Container (Python)                       │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │ • Read CSV headers                                       │   │
│  │ • Sample first 100 rows                                  │   │
│  │ • Detect column types (INT, VARCHAR, DATE, etc.)        │   │
│  │ • Sanitize column names (spaces → underscores)          │   │
│  │ • Generate CREATE TABLE statement                        │   │
│  └──────────────────────────────────────────────────────────┘   │
└────────────────────────────┬────────────────────────────────────┘
                             │ 2. Create Table & Load Data
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   MySQL 8.0 Database                             │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │  benchmark_db                                            │   │
│  │  └── benchmark_data (auto-generated schema)             │   │
│  │      ├── id (INT AUTO_INCREMENT PRIMARY KEY)            │   │
│  │      ├── <dynamic columns based on CSV>                 │   │
│  │      └── created_at (TIMESTAMP)                         │   │
│  └──────────────────────────────────────────────────────────┘   │
│                                                                   │
│  Exposed on: localhost:3306                                      │
└────────────┬──────────────────────────┬─────────────────────────┘
             │                          │
             │ 3. Your App Connects     │ 4. Metrics Collection
             ▼                          ▼
┌─────────────────────────┐  ┌──────────────────────────────────┐
│   YOUR APPLICATION       │  │   Metrics Exporter (Python)      │
│                         │  │   ┌──────────────────────────┐    │
│  • Python               │  │   │ • Threads Connected      │    │
│  • Node.js              │  │   │ • Active Queries         │    │
│  • Java                 │  │   │ • Queries Per Second     │    │
│  • Go                   │  │   │ • Slow Queries           │    │
│  • Any language!        │  │   │ • Buffer Pool Hit Rate   │    │
│                         │  │   │ • Network Traffic        │    │
│  Connects to:           │  │   │ • Table Locks            │    │
│  localhost:3306         │  │   └──────────────────────────┘    │
└─────────────────────────┘  │   Exposed on: localhost:8000      │
                             └──────────────┬───────────────────┘
                                            │ 5. Export Metrics
                                            ▼
                             ┌──────────────────────────────────┐
                             │   Prometheus                      │
                             │   • Scrapes metrics every 5s     │
                             │   • Stores time-series data      │
                             │                                  │
                             │   Exposed on: localhost:9090      │
                             └──────────────┬───────────────────┘
                                            │ 6. Query Metrics
                                            ▼
                             ┌──────────────────────────────────┐
                             │   Grafana Dashboard              │
                             │   • Real-time visualization      │
                             │   • Pre-built dashboards         │
                             │   • Auto-refreshing every 5s     │
                             │                                  │
                             │   Access: localhost:3000         │
                             │   Login: admin / admin           │
                             └──────────────────────────────────┘
```

## Type Detection Examples

```
CSV Column Value        Sample Data           Detected Type
───────────────────────────────────────────────────────────────
Integers (small)        1, 2, 3, 100         → TINYINT UNSIGNED
Integers (medium)       1000, 5000, 10000    → INT UNSIGNED
Decimals               10.50, 99.99, 250.75  → DECIMAL(10,2)
High Precision         3.14159265359         → DECIMAL(20,10)
Booleans               true, false, yes, no  → BOOLEAN
Dates                  2022-05-18            → DATE
DateTimes              2022-05-18 10:30:00   → DATETIME
Short Text             "Hello", "World"      → VARCHAR(100)
Medium Text            "A longer sentence"   → VARCHAR(255)
Long Text              "Very long paragraph" → TEXT
```

## Column Name Sanitization

```
Original Name          Sanitized Name
─────────────────────────────────────────
"Posted On"         → posted_on
"Area Type"         → area_type
"Sp. Atk"          → sp__atk
"#"                → col_#
"Type 1"           → type_1
"index"            → index_col (reserved word)
```

## Container Startup Sequence

```
1. docker-compose up -d
   │
   ├─→ MySQL Container
   │   └─→ Waits for healthcheck (ready to accept connections)
   │
   ├─→ CSV Loader Container (waits for MySQL healthy)
   │   ├─→ Analyzes CSV structure
   │   ├─→ Creates table with inferred schema
   │   ├─→ Loads all data
   │   └─→ Exits (one-time job)
   │
   ├─→ Metrics Exporter (waits for CSV loader completion)
   │   └─→ Starts collecting metrics every 5 seconds
   │
   ├─→ Prometheus
   │   └─→ Scrapes metrics from exporter
   │
   └─→ Grafana
       └─→ Displays metrics from Prometheus
```

## Real-World Usage Pattern

```
Developer Workflow:
┌─────────────────────┐
│ 1. Get CSV dataset  │
│    (from anywhere!) │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│ 2. Replace          │
│    init-db/data.csv │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│ 3. docker-compose   │
│    up -d            │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│ 4. Connect app to   │
│    localhost:3306   │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│ 5. Run benchmarks   │
│    & view metrics   │
└──────────┬──────────┘
           │
┌──────────▼──────────┐
│ 6. Want different   │
│    dataset?         │
│    → docker-compose │
│      down -v        │
│    → Replace CSV    │
│    → Repeat!        │
└─────────────────────┘
```

## Benefits of This Architecture

✅ **Zero Configuration**: Just drop any CSV file
✅ **Type Safety**: Intelligent type detection
✅ **Performance**: Optimized MySQL types (TINYINT vs BIGINT)
✅ **Monitoring**: Real-time metrics out of the box
✅ **Flexible**: Works with ANY CSV format
✅ **Isolated**: Containerized, no system pollution
✅ **Reproducible**: Same results every time
✅ **Scalable**: Can handle millions of rows

## Common Use Cases

```
Use Case                    What You Test
──────────────────────────────────────────────────────────────
ORM Performance          → Query generation efficiency
Connection Pooling       → Connection behavior under load
Query Optimization       → Index usage, query plans
Data Migration          → Import/export strategies
Framework Comparison    → Speed across different frameworks
Load Testing            → Performance under concurrent users
Cache Effectiveness     → Buffer pool hit rates
Lock Contention         → Transaction isolation issues
```
