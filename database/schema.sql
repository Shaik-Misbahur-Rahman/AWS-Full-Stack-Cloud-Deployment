
-- =====================================================
-- ShopSphere E-Commerce Application
-- Database Schema
-- Database Engine: MySQL
-- Cloud Database: Amazon RDS
-- =====================================================

-- Create database
CREATE DATABASE IF NOT EXISTS shopsphere;

-- Select database
USE shopsphere;


-- =====================================================
-- 1. CUSTOMER TABLE
-- Stores customer account information
-- =====================================================

CREATE TABLE IF NOT EXISTS customer (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(120) NOT NULL,
    email VARCHAR(150) NOT NULL,
    password_hash VARCHAR(255) DEFAULT NULL,

    PRIMARY KEY (id),
    UNIQUE KEY email (email)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;


-- =====================================================
-- 2. PRODUCT TABLE
-- Stores product catalog information
-- =====================================================

CREATE TABLE IF NOT EXISTS product (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    category VARCHAR(80) NOT NULL,
    description TEXT,
    price FLOAT NOT NULL,
    image VARCHAR(500) DEFAULT NULL,
    stock INT DEFAULT NULL,

    PRIMARY KEY (id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;


-- =====================================================
-- 3. ORDER TABLE
-- Stores customer order information
-- =====================================================

CREATE TABLE IF NOT EXISTS `order` (
    id INT NOT NULL AUTO_INCREMENT,
    customer_id INT DEFAULT NULL,
    total_amount FLOAT NOT NULL,
    status VARCHAR(30) DEFAULT NULL,
    created_at DATETIME DEFAULT NULL,

    PRIMARY KEY (id),
    KEY customer_id (customer_id),

    CONSTRAINT order_ibfk_1
        FOREIGN KEY (customer_id)
        REFERENCES customer (id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;


-- =====================================================
-- 4. ORDER ITEM TABLE
-- Stores products associated with each order
-- =====================================================

CREATE TABLE IF NOT EXISTS order_item (
    id INT NOT NULL AUTO_INCREMENT,
    order_id INT DEFAULT NULL,
    product_id INT DEFAULT NULL,
    quantity INT NOT NULL,
    price FLOAT NOT NULL,

    PRIMARY KEY (id),
    KEY order_id (order_id),
    KEY product_id (product_id),

    CONSTRAINT order_item_ibfk_1
        FOREIGN KEY (order_id)
        REFERENCES `order` (id),

    CONSTRAINT order_item_ibfk_2
        FOREIGN KEY (product_id)
        REFERENCES product (id)

) ENGINE=InnoDB
  DEFAULT CHARSET=utf8mb4
  COLLATE=utf8mb4_0900_ai_ci;


-- =====================================================
-- End of ShopSphere Database Schema
-- =====================================================
