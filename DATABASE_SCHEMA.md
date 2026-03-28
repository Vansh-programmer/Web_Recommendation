# PC Recommendation System - Database Schema

## Database Overview
- **Database Name**: `pc`
- **Database User**: `pcapp`
- **Total Tables**: 4
- **Total Records**: 28 components + 2 users + sample cart & builds

---

## Table Structure

### 1. USERS Table
Stores user account information for the system.

```sql
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Unique user identifier |
| `username` | VARCHAR(50) | NOT NULL, UNIQUE | User login name |
| `password` | VARCHAR(100) | NOT NULL | User password (plaintext for demo) |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Account creation timestamp |

**Sample Data**:
```
id | username   | password    | created_at
1  | john_doe   | password123 | 2026-02-04 19:05:53
2  | jane_smith | secure456   | 2026-02-04 19:05:53
```

---

### 2. COMPONENTS Table
Stores all PC hardware components (CPU, GPU, RAM, etc.)

```sql
CREATE TABLE components (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    socket VARCHAR(50),
    price INT NOT NULL,
    image VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Component unique ID |
| `name` | VARCHAR(100) | NOT NULL | Component name (e.g., "Ryzen 5 5600X") |
| `category` | VARCHAR(50) | NOT NULL | Component type (CPU, GPU, RAM, PSU, etc.) |
| `socket` | VARCHAR(50) | NULLABLE | Socket type (e.g., "AM4", "LGA1700") |
| `price` | INT | NOT NULL | Price in rupees (₹) |
| `image` | VARCHAR(100) | NULLABLE | Image file name |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Record creation time |

**Categories**: CPU, GPU, Motherboard, RAM, Storage, PSU, Case

**Sample Data**:
```
id | name             | category | socket  | price  | image
1  | Ryzen 5 5600X    | CPU      | AM4     | 15000  | NULL
2  | Intel i5-11400   | CPU      | LGA1200 | 14000  | NULL
5  | GeForce RTX 3060 | GPU      | NULL    | 25000  | NULL
10 | 16GB DDR4 RAM    | RAM      | NULL    | 5000   | NULL
20 | 512GB SSD        | Storage  | NULL    | 4000   | NULL
```

**Total Records**: 28 components (4 per category × 7 categories)

---

### 3. CART Table
Stores items in user shopping carts (Many-to-Many relationship)

```sql
CREATE TABLE cart (
    id INT PRIMARY KEY AUTO_INCREMENT,
    userid INT NOT NULL,
    component_id INT NOT NULL,
    quantity INT DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (component_id) REFERENCES components(id)
);
```

| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Cart item ID |
| `userid` | INT | NOT NULL | User ID (reference) |
| `component_id` | INT | NOT NULL, FK | Component ID (Foreign Key) |
| `quantity` | INT | DEFAULT 1 | Quantity of items |
| `added_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Time added to cart |

**Foreign Key**:
- `component_id` → `components.id`

**Sample Usage**:
```
Cart for user_id=1:
- Component 1 (Ryzen 5) × 1
- Component 5 (RTX 3060) × 1
- Component 10 (RAM) × 2
```

---

### 4. SAVED_BUILDS Table
Stores PC build recommendations created by users

```sql
CREATE TABLE saved_builds (
    id INT PRIMARY KEY AUTO_INCREMENT,
    userid INT NOT NULL,
    usecase VARCHAR(50),
    total_price INT,
    build_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

| Column | Type | Constraint | Description |
|--------|------|-----------|-------------|
| `id` | INT | PRIMARY KEY, AUTO_INCREMENT | Build ID |
| `userid` | INT | NOT NULL | User who created build |
| `usecase` | VARCHAR(50) | NULLABLE | Use case (gaming, workstation, office) |
| `total_price` | INT | NULLABLE | Total build cost in rupees |
| `build_data` | JSON | NULLABLE | Complete build data (all components) |
| `created_at` | TIMESTAMP | DEFAULT CURRENT_TIMESTAMP | Creation timestamp |

**Sample Build Data** (JSON format):
```json
{
  "cpu": {"id": 1, "name": "Ryzen 5 5600X", "price": 15000},
  "gpu": {"id": 5, "name": "GeForce RTX 3060", "price": 25000},
  "motherboard": {"id": 10, "name": "B550 Pro", "price": 12000},
  "ram": {"id": 15, "name": "16GB DDR4", "price": 5000},
  "storage": {"id": 20, "name": "512GB SSD", "price": 4000},
  "psu": {"id": 25, "name": "650W Gold", "price": 6000},
  "case": {"id": 28, "name": "Gaming Case", "price": 3000}
}
```

---

## Entity Relationship Diagram (ER Diagram)

```
┌─────────────┐
│    USERS    │
├─────────────┤
│ id (PK)     │
│ username    │
│ password    │
│ created_at  │
└─────────────┘
       │
       │ 1:N (userid)
       │
       ├─────────────────────┐
       │                     │
       ▼                     ▼
┌─────────────┐      ┌──────────────┐
│    CART     │      │ SAVED_BUILDS │
├─────────────┤      ├──────────────┤
│ id (PK)     │      │ id (PK)      │
│ userid (FK) │      │ userid (FK)  │
│ component.. │      │ usecase      │
│ quantity    │      │ total_price  │
│ added_at    │      │ build_data   │
└─────────────┘      │ created_at   │
       │             └──────────────┘
       │
       │ N:1 (component_id FK)
       │
       ▼
┌──────────────────┐
│   COMPONENTS     │
├──────────────────┤
│ id (PK)          │
│ name             │
│ category         │
│ socket           │
│ price            │
│ image            │
│ created_at       │
└──────────────────┘
```

---

## Relationships Summary

| From Table | To Table | Relationship | Join Column | Type |
|-----------|----------|-------------|------------|------|
| CART | COMPONENTS | N:1 | component_id | Foreign Key |
| CART | USERS | N:1 | userid | Reference |
| SAVED_BUILDS | USERS | N:1 | userid | Reference |

---

## Database Statistics

| Table | Records | Purpose |
|-------|---------|---------|
| USERS | 2 | User accounts (john_doe, jane_smith) |
| COMPONENTS | 28 | 7 categories × 4 items per category |
| CART | Variable | Shopping cart items |
| SAVED_BUILDS | Variable | Saved PC build recommendations |

---

## Component Categories

```
1. CPU (4 items)
   - Ryzen 5 5600X (₹15,000)
   - Intel i5-11400 (₹14,000)
   - Ryzen 9 5950X (₹45,000)
   - Intel i9-12900K (₹55,000)

2. GPU (4 items)
   - GeForce RTX 3060 (₹25,000)
   - RTX 3070 Ti (₹55,000)
   - RTX 4090 (₹180,000)
   - RX 7900 XT (₹65,000)

3. Motherboard (4 items)
   - B550 Pro
   - Z790 Master
   - X870-E
   - B650 Steel Legend

4. RAM (4 items)
   - 8GB DDR4
   - 16GB DDR4
   - 32GB DDR5
   - 64GB DDR5

5. Storage (4 items)
   - 256GB SSD
   - 512GB SSD
   - 1TB SSD
   - 2TB SSD

6. PSU (4 items)
   - 450W Bronze
   - 650W Gold
   - 850W Platinum
   - 1000W Titanium

7. Case (4 items)
   - Budget Case
   - Gaming Case
   - Premium Case
   - Workstation Case
```

---

## Key Features

✅ **Relational Database**: Proper normalization with foreign keys  
✅ **Scalability**: Supports multiple users and unlimited builds  
✅ **Data Integrity**: Foreign key constraints prevent orphaned records  
✅ **Timestamps**: Track creation and modification times  
✅ **JSON Support**: Store complex build data efficiently  

---

## Connection Details

**Host**: localhost  
**Port**: 3306  
**Database**: pc  
**User**: pcapp  
**Password**: pcapp123  

---

## SQL Queries for Analysis

### Get user cart items
```sql
SELECT u.username, c.name, ca.quantity 
FROM cart ca
JOIN users u ON ca.userid = u.id
JOIN components c ON ca.component_id = c.id;
```

### Get all components by category
```sql
SELECT category, COUNT(*) as count, AVG(price) as avg_price
FROM components
GROUP BY category;
```

### Get saved builds for a user
```sql
SELECT id, usecase, total_price, created_at 
FROM saved_builds 
WHERE userid = 1;
```

### Get most expensive components
```sql
SELECT id, name, category, price
FROM components
ORDER BY price DESC
LIMIT 10;
```

---

**Last Updated**: 2026-02-04  
**Database Version**: MySQL 8.0+  
**Character Set**: utf8mb4
