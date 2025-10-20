import time
from prometheus_client import start_http_server, Gauge, Counter
import pymysql
from config import DB_CONFIG

# Define metrics
active_connections = Gauge('db_active_connections', 'Number of active connections')
total_connections = Counter('db_total_connections_total', 'Total connections since start')
queries_per_second = Gauge('db_queries_per_second', 'Queries executed per second')
slow_queries = Counter('db_slow_queries_total', 'Total number of slow queries')
aborted_connections = Counter('db_aborted_connections_total', 'Aborted connections')
threads_connected = Gauge('db_threads_connected', 'Currently open connections')
threads_running = Gauge('db_threads_running', 'Number of threads executing queries')
table_locks_waited = Counter('db_table_locks_waited_total', 'Table locks that had to wait')
innodb_buffer_pool_hit_rate = Gauge('db_innodb_buffer_pool_hit_rate', 'InnoDB buffer pool hit rate percentage')
bytes_received = Counter('db_bytes_received_total', 'Bytes received from all clients')
bytes_sent = Counter('db_bytes_sent_total', 'Bytes sent to all clients')

# Track previous values for rate calculations
previous_values = {}

class MySQLMetrics:
    @staticmethod
    def get_status_variable(cursor, variable_name):
        cursor.execute(f"SHOW GLOBAL STATUS LIKE '{variable_name}'")
        result = cursor.fetchone()
        return int(result[1]) if result else 0
    
    @staticmethod
    def calculate_buffer_pool_hit_rate(cursor):
        cursor.execute("SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_read_requests'")
        read_requests = int(cursor.fetchone()[1])
        
        cursor.execute("SHOW GLOBAL STATUS LIKE 'Innodb_buffer_pool_reads'")
        reads = int(cursor.fetchone()[1])
        
        if read_requests > 0:
            hit_rate = ((read_requests - reads) / read_requests) * 100
            return hit_rate
        return 0

def collect_metrics():
    """Collect metrics from MySQL database"""
    global previous_values
    
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        
        # Connection metrics
        threads_conn = MySQLMetrics.get_status_variable(cursor, 'Threads_connected')
        threads_run = MySQLMetrics.get_status_variable(cursor, 'Threads_running')
        threads_connected.set(threads_conn)
        threads_running.set(threads_run)
        
        # Active connections
        active_connections.set(threads_run)
        
        # Total connections
        total_conn = MySQLMetrics.get_status_variable(cursor, 'Connections')
        if 'Connections' in previous_values:
            total_connections.inc(total_conn - previous_values['Connections'])
        previous_values['Connections'] = total_conn
        
        # Aborted connections
        aborted_conn = MySQLMetrics.get_status_variable(cursor, 'Aborted_connects')
        if 'Aborted_connects' in previous_values:
            aborted_connections.inc(aborted_conn - previous_values['Aborted_connects'])
        previous_values['Aborted_connects'] = aborted_conn
        
        # Query metrics
        questions = MySQLMetrics.get_status_variable(cursor, 'Questions')
        if 'Questions' in previous_values and 'timestamp' in previous_values:
            time_diff = time.time() - previous_values['timestamp']
            if time_diff > 0:
                qps = (questions - previous_values['Questions']) / time_diff
                queries_per_second.set(qps)
        previous_values['Questions'] = questions
        previous_values['timestamp'] = time.time()
        
        # Slow queries
        slow_q = MySQLMetrics.get_status_variable(cursor, 'Slow_queries')
        if 'Slow_queries' in previous_values:
            slow_queries.inc(slow_q - previous_values['Slow_queries'])
        previous_values['Slow_queries'] = slow_q
        
        # Table locks
        locks_waited = MySQLMetrics.get_status_variable(cursor, 'Table_locks_waited')
        if 'Table_locks_waited' in previous_values:
            table_locks_waited.inc(locks_waited - previous_values['Table_locks_waited'])
        previous_values['Table_locks_waited'] = locks_waited
        
        # InnoDB buffer pool hit rate
        hit_rate = MySQLMetrics.calculate_buffer_pool_hit_rate(cursor)
        innodb_buffer_pool_hit_rate.set(hit_rate)
        
        # Network traffic
        bytes_recv = MySQLMetrics.get_status_variable(cursor, 'Bytes_received')
        bytes_snt = MySQLMetrics.get_status_variable(cursor, 'Bytes_sent')
        if 'Bytes_received' in previous_values:
            bytes_received.inc(bytes_recv - previous_values['Bytes_received'])
            bytes_sent.inc(bytes_snt - previous_values['Bytes_sent'])
        previous_values['Bytes_received'] = bytes_recv
        previous_values['Bytes_sent'] = bytes_snt
        
        cursor.close()
        conn.close()
        
        print(f"Metrics collected: Threads connected={threads_conn}, Threads running={threads_run}, QPS={queries_per_second._value.get():.2f}")
        
    except Exception as e:
        print(f"Error collecting metrics: {e}")

if __name__ == '__main__':
    start_http_server(8000)
    print("Metrics server started on port 8000")
    print("Collecting MySQL metrics every 5 seconds...")
    
    while True:
        collect_metrics()
        time.sleep(5)
