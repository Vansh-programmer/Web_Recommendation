# PC Recommendation System - Project Logic Guide

This document explains how the project works internally.

## 1. End-to-End Flow

1. User opens dashboard.
2. User either browses parts by category or generates a recommended build.
3. Recommendation engine allocates budget by use-case, picks best-fit parts per category, then saves build in session.
4. Admin can add/update/delete parts.
5. Component images are served from database BLOB fields.
6. Database setup script can create schema, seed data, and migrate old folder images into DB.

## 2. Code Structure

- app entrypoint: app.py
- app factory: pc_app/__init__.py
- configuration: pc_app/config.py
- db layer: pc_app/db.py
- public routes: pc_app/routes/public.py
- admin routes: pc_app/routes/admin.py
- image helper: pc_app/image_utils.py
- setup and seeding: setup_db.py

## 3. Recommendation Logic

Recommendation route: /recommend

Core logic:

1. Define fixed categories:
   - CPU, GPU, Motherboard, RAM, Storage, PSU, Case
2. Choose allocation preset by use case:
   - gaming
   - workstation
   - office
3. For each category:
   - compute category budget as total_budget * category_percentage
   - fetch the highest-priced part under that category budget
   - if none found, fetch the cheapest part in that category
4. Append selected part to build list.
5. Sum part prices for final build total.
6. Save generated build object to session list saved_builds.

This produces a complete build even for small budgets by using fallback-to-cheapest logic.

## 4. Database Creation Logic

Database setup script: setup_db.py

What create_database() does:

1. Reads connection credentials from environment variables.
2. Tries connection credentials in fallback order.
3. Creates database pc if it does not exist.
4. Creates or updates required tables:
   - users
   - components
   - cart
   - saved_builds
5. Ensures image columns exist in components:
   - image_data LONGBLOB
   - image_mime VARCHAR(100)
6. Seeds sample component data and sample users.
7. Migrates image files from static/uploads into DB BLOB fields.
8. Prints setup summary and troubleshooting hints.

## 5. Database Schema

### users
- id (PK)
- username (UNIQUE)
- password
- created_at

### components
- id (PK)
- name
- category
- socket
- price
- image (legacy filename)
- image_data (LONGBLOB)
- image_mime (MIME type)
- created_at

### cart
- id (PK)
- userid
- component_id (FK -> components.id)
- quantity
- added_at

### saved_builds
- id (PK)
- userid
- usecase
- total_price
- build_data (JSON)
- created_at

## 6. ERD Diagram

```mermaid
erDiagram
    USERS {
        int id PK
        varchar username
        varchar password
        timestamp created_at
    }

    COMPONENTS {
        int id PK
        varchar name
        varchar category
        varchar socket
        int price
        varchar image
        blob image_data
        varchar image_mime
        timestamp created_at
    }

    CART {
        int id PK
        int userid
        int component_id FK
        int quantity
        timestamp added_at
    }

    SAVED_BUILDS {
        int id PK
        int userid
        varchar usecase
        int total_price
        json build_data
        timestamp created_at
    }

    COMPONENTS ||--o{ CART : referenced_by
    USERS ||--o{ CART : owns
    USERS ||--o{ SAVED_BUILDS : owns
```

## 7. Image Storage Logic

Current runtime behavior:

- Images are fetched via route /component-image/<component_id>.
- Route reads image_data and image_mime from components table.
- If image_data exists, returns binary image response.
- If missing, returns a tiny transparent placeholder image.

Setup/migration behavior:

- setup_db.py scans components rows missing image_data.
- It searches matching files in static/uploads.
- If found, it stores bytes in image_data and MIME in image_mime.

## 8. Manual Database Creation (without setup_db.py)

Use this when you want full manual SQL control.

### Step 1: Login to MySQL

```bash
sudo mysql
```

### Step 2: Create database and app user

```sql
CREATE DATABASE IF NOT EXISTS pc;
CREATE USER IF NOT EXISTS 'pcapp'@'localhost' IDENTIFIED BY 'jaat';
GRANT ALL PRIVILEGES ON pc.* TO 'pcapp'@'localhost';
FLUSH PRIVILEGES;
```

### Step 3: Select database

```sql
USE pc;
```

### Step 4: Create tables

```sql
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS components (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    socket VARCHAR(50),
    price INT NOT NULL,
    image VARCHAR(100),
    image_data LONGBLOB,
    image_mime VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS cart (
    id INT AUTO_INCREMENT PRIMARY KEY,
    userid INT NOT NULL,
    component_id INT NOT NULL,
    quantity INT DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (component_id) REFERENCES components(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS saved_builds (
    id INT AUTO_INCREMENT PRIMARY KEY,
    userid INT NOT NULL,
    usecase VARCHAR(50),
    total_price INT,
    build_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Step 5: Verify schema

```sql
SHOW TABLES;
DESCRIBE components;
```

### Step 6: Exit and run app

```bash
exit
python3 app.py
```

## 9. Environment Variables Used

- DB_HOST
- DB_PORT
- DB_NAME
- DB_USER
- DB_PASSWORD
- DB_ADMIN_USER
- DB_ADMIN_PASSWORD
- APP_DB_USER
- APP_DB_PASSWORD
- ADMIN_USERNAME
- ADMIN_PASSWORD
- APP_SECRET_KEY

## 10. Practical Notes for Beginners

- If setup_db.py says mysql connector missing, install requirements first.
- If you get MySQL access denied (1045/1698), create/grant user manually with sudo mysql.
- If app cannot start on port 3000, another process is already using it.
- For development, run setup_db.py once, then run app.py normally.
