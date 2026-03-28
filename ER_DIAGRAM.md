# Database ER Diagram & SQL Schema

## Visual ER Diagram (ASCII)

```
╔══════════════════════════════════════════════════════════════════════════════╗
║                     PC RECOMMENDATION SYSTEM DATABASE                        ║
╚══════════════════════════════════════════════════════════════════════════════╝

┌────────────────────────────┐
│         USERS              │
├────────────────────────────┤
│ PK │ id          : INT     │
│    │ username    : VARCHAR │ ◄──┐
│    │ password    : VARCHAR │    │
│    │ created_at  : TIMESTAMP    │ 1:N
└────────────────────────────┘    │
                                  │
                    ┌─────────────┴──────────────┐
                    │                            │
                    ▼                            ▼
        ┌─────────────────────┐      ┌──────────────────┐
        │       CART          │      │   SAVED_BUILDS   │
        ├─────────────────────┤      ├──────────────────┤
        │ PK │ id            │      │ PK │ id          │
        │ FK │ userid        │      │ FK │ userid      │
        │ FK │ component_id  │      │    │ usecase     │
        │    │ quantity      │      │    │ total_price │
        │    │ added_at      │      │    │ build_data  │
        └─────────────────────┘      │    │ created_at  │
             │                       └──────────────────┘
             │ N:1
             │ component_id (FK)
             │
             ▼
        ┌──────────────────────────┐
        │     COMPONENTS           │
        ├──────────────────────────┤
        │ PK │ id        : INT     │
        │    │ name      : VARCHAR │
        │    │ category  : VARCHAR │
        │    │ socket    : VARCHAR │
        │    │ price     : INT     │
        │    │ image     : VARCHAR │
        │    │ created_at: TIMESTAMP
        └──────────────────────────┘

Legend:
  PK = Primary Key
  FK = Foreign Key
  ◄── = Relationship Direction
```

---

## Detailed Relationship Matrix

```
┌──────────────────────────────────────────────────────────────────┐
│                    RELATIONSHIP DETAILS                          │
├──────────────────────────────────────────────────────────────────┤
│ From Table      │ To Table    │ Relationship │ Join Key         │
├─────────────────┼─────────────┼──────────────┼──────────────────┤
│ CART            │ COMPONENTS  │ N:1          │ component_id (FK)│
│ CART            │ USERS       │ N:1          │ userid (FK)      │
│ SAVED_BUILDS    │ USERS       │ N:1          │ userid (FK)      │
└──────────────────────────────────────────────────────────────────┘
```

---

## Complete SQL Schema

```sql
-- Create Database
CREATE DATABASE IF NOT EXISTS pc;
USE pc;

-- Table 1: USERS
CREATE TABLE users (
    id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(50) NOT NULL UNIQUE,
    password VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table 2: COMPONENTS
CREATE TABLE components (
    id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    socket VARCHAR(50),
    price INT NOT NULL,
    image VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_category (category),
    INDEX idx_price (price)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table 3: CART (Shopping Cart)
CREATE TABLE cart (
    id INT PRIMARY KEY AUTO_INCREMENT,
    userid INT NOT NULL,
    component_id INT NOT NULL,
    quantity INT DEFAULT 1,
    added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (component_id) REFERENCES components(id) ON DELETE CASCADE,
    INDEX idx_userid (userid),
    INDEX idx_component (component_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Table 4: SAVED_BUILDS
CREATE TABLE saved_builds (
    id INT PRIMARY KEY AUTO_INCREMENT,
    userid INT NOT NULL,
    usecase VARCHAR(50),
    total_price INT,
    build_data JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_userid (userid),
    INDEX idx_usecase (usecase),
    CONSTRAINT fk_saved_builds_user FOREIGN KEY (userid) 
        REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
```

---

## Data Model Explanation

### USERS Table
- **Purpose**: Store user authentication and profile information
- **Primary Key**: `id` (auto-incremented)
- **Uniqueness**: `username` (no duplicate usernames)
- **Relationships**: 1 user has N cart items and N saved builds

### COMPONENTS Table
- **Purpose**: Store all available PC hardware components
- **Primary Key**: `id` (auto-incremented)
- **Categories**: CPU, GPU, Motherboard, RAM, Storage, PSU, Case
- **Relationships**: Referenced by CART and SAVED_BUILDS tables

### CART Table
- **Purpose**: Shopping cart for individual users
- **Primary Key**: `id`
- **Foreign Keys**: 
  - `component_id` → components.id
  - `userid` → users.id (implicit in application)
- **Relationships**: Many components per user, many carts per component

### SAVED_BUILDS Table
- **Purpose**: Store recommended PC builds for users
- **Primary Key**: `id`
- **Foreign Key**: `userid` → users.id
- **Build Data**: JSON format storing complete build configuration
- **Relationships**: One user can have many saved builds

---

## Cardinality Summary

```
USERS (1) ──────┬────── (N) CART
                └────── (N) SAVED_BUILDS

COMPONENTS (1) ──── (N) CART
```

**Cardinality Notation**:
- 1:1 = One-to-One
- 1:N = One-to-Many
- N:N = Many-to-Many (resolved through junction table)

---

## Normalization Level

✓ **First Normal Form (1NF)**:
  - All attributes are atomic
  - No repeating groups

✓ **Second Normal Form (2NF)**:
  - All non-key attributes are fully dependent on the primary key
  - No partial dependencies

✓ **Third Normal Form (3NF)**:
  - No transitive dependencies
  - All non-key attributes depend only on the primary key

**Level: 3NF** (Well-normalized relational database)

---

## Sample Data Distribution

```
USERS:           2 records
├─ john_doe
└─ jane_smith

COMPONENTS:     28 records
├─ CPU:          4 records
├─ GPU:          4 records
├─ Motherboard:  4 records
├─ RAM:          4 records
├─ Storage:      4 records
├─ PSU:          4 records
└─ Case:         4 records

CART:           Variable (Shopping cart items)
SAVED_BUILDS:   Variable (User recommendations)
```

---

## Indexes for Performance

```sql
-- Primary Keys (Automatic Indexes)
- users.id
- components.id
- cart.id
- saved_builds.id

-- Additional Indexes
- users.username (UNIQUE)
- components.category
- components.price
- cart.userid
- cart.component_id
- saved_builds.userid
- saved_builds.usecase
```

---

## Constraints Enforcement

| Constraint | Table | Column | Rule |
|-----------|-------|--------|------|
| PRIMARY KEY | users | id | Uniquely identify each user |
| UNIQUE | users | username | No duplicate usernames |
| NOT NULL | users | username, password | Required fields |
| PRIMARY KEY | components | id | Uniquely identify each component |
| NOT NULL | components | name, category, price | Required fields |
| FOREIGN KEY | cart | component_id | References components(id) |
| DEFAULT | cart | quantity | Default value 1 |
| PRIMARY KEY | saved_builds | id | Uniquely identify each build |
| FOREIGN KEY | saved_builds | userid | References users(id) |

---

## Database Access Patterns

### Read-Heavy Operations
```sql
-- Browse components by category
SELECT * FROM components WHERE category = 'CPU';

-- Get user's cart
SELECT c.*, com.name FROM cart c 
JOIN components com ON c.component_id = com.id 
WHERE c.userid = 1;

-- Get user's saved builds
SELECT * FROM saved_builds WHERE userid = 1;
```

### Write Operations
```sql
-- Add to cart
INSERT INTO cart (userid, component_id, quantity) 
VALUES (1, 5, 1);

-- Update cart quantity
UPDATE cart SET quantity = 2 WHERE id = 10;

-- Save build
INSERT INTO saved_builds (userid, usecase, total_price, build_data) 
VALUES (1, 'gaming', 150000, JSON_OBJECT(...));

-- Delete from cart
DELETE FROM cart WHERE id = 10;
```

---

## Scalability Considerations

✓ **Auto-increment IDs**: Efficient integer-based primary keys  
✓ **Timestamps**: Track data changes without audit tables  
✓ **JSON Support**: Store complex nested data in single column  
✓ **Indexes**: Optimized for common queries (category, price, userid)  
✓ **Foreign Keys**: Maintain referential integrity automatically  

---

## Security Notes

⚠️ **Current Demo Limitations**:
- Passwords stored in plaintext (SHOULD be hashed in production)
- No encryption of sensitive data
- No password reset mechanism
- No user session tracking

**Recommendations for Production**:
1. Hash passwords with bcrypt/scrypt
2. Add user roles (admin, customer)
3. Implement audit logging table
4. Add session/token authentication table
5. Encrypt sensitive data fields
6. Add data backup procedures

---

**Database Design Date**: 2026-02-04  
**Last Modified**: 2026-02-04  
**Designer**: PC Recommendation System Project
