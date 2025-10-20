"""
Example Python script to test the MySQL benchmark system.
Run this script while the Docker containers are running to generate database activity.
"""

import pymysql
import time
import random

def connect_to_db():
    """Create a connection to the MySQL database"""
    return pymysql.connect(
        host='localhost',
        port=3306,
        user='root',
        password='rootpassword',
        database='benchmark_db'
    )

def run_benchmark_queries():
    """Run various queries to generate metrics"""
    conn = connect_to_db()
    cursor = conn.cursor()
    
    print("Starting benchmark queries...")
    print("Watch the Grafana dashboard at http://localhost:3000")
    print("Press Ctrl+C to stop\n")
    
    query_count = 0
    
    try:
        while True:
            query_type = random.choice(['select_all', 'select_category', 'insert', 'update'])
            
            if query_type == 'select_all':
                cursor.execute("SELECT * FROM benchmark_data")
                results = cursor.fetchall()
                print(f"Query {query_count}: Selected {len(results)} rows")
                
            elif query_type == 'select_category':
                category = random.choice(['Electronics', 'Books', 'Furniture'])
                cursor.execute("SELECT * FROM benchmark_data WHERE category = %s", (category,))
                results = cursor.fetchall()
                print(f"Query {query_count}: Selected {len(results)} rows from {category}")
                
            elif query_type == 'insert':
                name = f"Test Product {random.randint(1000, 9999)}"
                value = round(random.uniform(10, 1000), 2)
                category = random.choice(['Electronics', 'Books', 'Furniture'])
                cursor.execute(
                    "INSERT INTO benchmark_data (name, value, category) VALUES (%s, %s, %s)",
                    (name, value, category)
                )
                conn.commit()
                print(f"Query {query_count}: Inserted new product")
                
            elif query_type == 'update':
                new_value = round(random.uniform(10, 1000), 2)
                cursor.execute(
                    "UPDATE benchmark_data SET value = %s WHERE id = (SELECT id FROM (SELECT id FROM benchmark_data ORDER BY RAND() LIMIT 1) AS tmp)",
                    (new_value,)
                )
                conn.commit()
                print(f"Query {query_count}: Updated product value")
            
            query_count += 1
            
            # Random delay between queries (0.1 to 1 second)
            time.sleep(random.uniform(0.1, 1))
            
    except KeyboardInterrupt:
        print(f"\n\nBenchmark stopped after {query_count} queries")
        cursor.close()
        conn.close()

if __name__ == '__main__':
    print("="*60)
    print("MySQL Benchmark System - Test Script")
    print("="*60)
    print("\nMake sure Docker containers are running:")
    print("  docker-compose up -d")
    print("\nThis script will generate database activity for monitoring.")
    print("="*60 + "\n")
    
    try:
        run_benchmark_queries()
    except pymysql.Error as e:
        print(f"\nError connecting to database: {e}")
        print("Make sure the MySQL container is running and accessible.")
