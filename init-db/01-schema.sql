CREATE DATABASE IF NOT EXISTS benchmark_db;
USE benchmark_db;

CREATE TABLE IF NOT EXISTS benchmark_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(255),
    value DECIMAL(10,2),
    category VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
