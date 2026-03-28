# Database Architecture Overview (For Professor)

## System Overview

**Project**: PC Recommendation System  
**Database Type**: Relational Database (MySQL)  
**Normalization**: 3NF (Third Normal Form)  
**Current Scale**: 2 Users, 28 Components  
**Data Relationships**: Foreign Keys with Referential Integrity  

---

## Complete ER Diagram

```
╔════════════════════════════════════════════════════════════════════════════════════════════════════════════╗
║                        PC RECOMMENDATION SYSTEM - DATABASE SCHEMA (ER DIAGRAM)                            ║
╚════════════════════════════════════════════════════════════════════════════════════════════════════════════╝


                                    ┌─────────────────────────────────────────┐
                                    │          DATABASE: pc                   │
                                    │     MySQL 8.0+, utf8mb4 Charset         │
                                    └─────────────────────────────────────────┘


        ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
        ┃              TABLE: USERS                       ┃
        ┃  (User Authentication & Profile)               ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ ★ id          : INT (PRIMARY KEY)              ┃
        ┃   username    : VARCHAR(50) [UNIQUE]           ┃
        ┃   password    : VARCHAR(100) [NOT NULL]        ┃
        ┃   created_at  : TIMESTAMP (DEFAULT NOW())      ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ Indexes:                                       ┃
        ┃ - PRIMARY: id                                  ┃
        ┃ - UNIQUE: username                             ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ Sample Data: 2 Records                         ┃
        ┃ - john_doe / password123                       ┃
        ┃ - jane_smith / secure456                       ┃
        ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                 │                              │
                 │ 1:N Relationship            │ 1:N Relationship
                 │ (userid)                    │ (userid)
                 │                             │
                 ▼                             ▼
        ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓  ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
        ┃    TABLE: CART              ┃  ┃    TABLE: SAVED_BUILDS            ┃
        ┃ (Shopping Cart Items)       ┃  ┃ (Recommendation History)          ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ ★ id          : INT (PK)    ┃  ┃ ★ id          : INT (PK)         ┃
        ┃ ◆ userid      : INT (FK)    ┃  ┃ ◆ userid      : INT (FK)         ┃
        ┃ ◆ component.. : INT (FK) ───┼──╂─┐                               ┃
        ┃   quantity    : INT (D:1)   ┃  ┃  │  usecase    : VARCHAR(50)     ┃
        ┃   added_at    : TIMESTAMP   ┃  ┃  │  total_price: INT            ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫  ┃  │  build_data : JSON           ┃
        ┃ Constraints:                ┃  ┃  │  created_at : TIMESTAMP      ┃
        ┃ - FK: component_id→comp.id  ┃  ┣━━┷━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ - ON DELETE CASCADE          ┃  ┃ Constraints:                    ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫  ┃ - FK: userid→users.id           ┃
        ┃ Indexes:                    ┃  ┃ - ON DELETE CASCADE             ┃
        ┃ - PRIMARY: id               ┃  ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ - FOREIGN: userid           ┃  ┃ Indexes:                        ┃
        ┃ - FOREIGN: component_id     ┃  ┃ - PRIMARY: id                   ┃
        ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛  ┃ - FOREIGN: userid              ┃
                 │                        ┃ - usecase                       ┃
                 │                        ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
                 │
                 │ N:1 Relationship
                 │ (component_id FK)
                 │
                 ▼
        ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
        ┃                 TABLE: COMPONENTS                        ┃
        ┃        (Hardware Parts Database - 28 Items)             ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ ★ id        : INT (PRIMARY KEY)                        ┃
        ┃   name      : VARCHAR(100) [NOT NULL]                 ┃
        ┃   category  : VARCHAR(50) [NOT NULL]                  ┃
        ┃   socket    : VARCHAR(50) [NULLABLE]                  ┃
        ┃   price     : INT [NOT NULL]                          ┃
        ┃   image     : VARCHAR(100) [NULLABLE]                 ┃
        ┃   created_at: TIMESTAMP (DEFAULT NOW())               ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ Categories (7 × 4 = 28 items):                        ┃
        ┃ • CPU (4)          ├─ Processors                      ┃
        ┃ • GPU (4)          ├─ Graphics Cards                  ┃
        ┃ • Motherboard (4)  ├─ Main Boards                    ┃
        ┃ • RAM (4)          ├─ Memory                          ┃
        ┃ • Storage (4)      ├─ SSDs/HDDs                       ┃
        ┃ • PSU (4)          ├─ Power Supplies                  ┃
        ┃ • Case (4)         └─ Computer Cases                  ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ Indexes:                                              ┃
        ┃ - PRIMARY: id                                        ┃
        ┃ - INDEX: category (for filtering)                    ┃
        ┃ - INDEX: price (for sorting/filtering)               ┃
        ┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
        ┃ Price Range: ₹3,000 - ₹180,000                       ┃
        ┃ Average Price by Category: ₹20,000 - ₹45,000         ┃
        ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛

Legend:
  ★ = Primary Key (Unique identifier)
  ◆ = Foreign Key (Reference to another table)
  → = Relationship direction
  1:N = One-to-Many relationship
  N:1 = Many-to-One relationship
```

---

## Relationship Details

### Relationship 1: USERS → CART (1:N)
- **Relationship**: One user can have many shopping carts
- **Primary Key**: USERS.id
- **Foreign Key**: CART.userid
- **Cardinality**: 1 user : N cart items
- **Constraint**: NOT NULL (every cart item must belong to a user)
- **Cascade**: ON DELETE CASCADE (delete user → delete their cart)

### Relationship 2: USERS → SAVED_BUILDS (1:N)
- **Relationship**: One user can save many PC build configurations
- **Primary Key**: USERS.id
- **Foreign Key**: SAVED_BUILDS.userid
- **Cardinality**: 1 user : N builds
- **Constraint**: NOT NULL (every build belongs to a user)
- **Cascade**: ON DELETE CASCADE (delete user → delete their builds)

### Relationship 3: CART → COMPONENTS (N:1)
- **Relationship**: Many cart items reference one component
- **Primary Key**: COMPONENTS.id
- **Foreign Key**: CART.component_id
- **Cardinality**: N carts : 1 component
- **Constraint**: NOT NULL (every cart item must have a component)
- **Cascade**: ON DELETE CASCADE (delete component → remove from carts)

### Relationship 4: SAVED_BUILDS → COMPONENTS (Implicit via JSON)
- **Relationship**: Builds contain multiple components (stored in JSON)
- **Data Format**: JSON object with component details
- **Structure**: `{cpu, gpu, motherboard, ram, storage, psu, case}`
- **Flexibility**: Allows complex nested data without N:M junction table

---

## Data Flow Diagram

```
┌──────────────────────────────────────────────────────────────────────┐
│                         USER INTERACTION FLOW                        │
└──────────────────────────────────────────────────────────────────────┘

User Registration/Login
        │
        ▼
    ┌─────────────────┐
    │  Store in USERS │
    └─────────────────┘
            │
            ├─────────────────────┬────────────────────┐
            │                     │                    │
            ▼                     ▼                    ▼
    Browse Components      Add to Cart         Get Recommendation
            │                     │                    │
            ▼                     ▼                    ▼
    SELECT from          INSERT into CART      SELECT best components
    COMPONENTS by        with user_id &        from COMPONENTS
    category            component_id            by category & budget
            │                     │                    │
            │                     │                    ▼
            │                     │              Calculate build
            │                     │              Store in SAVED_BUILDS
            │                     │              with JSON data
            │                     │                    │
            ▼                     ▼                    ▼
         Display in            Display Cart         Save Build
         Web UI              View & Checkout     (Save to Database)
```

---

## Database Statistics & Metrics

| Metric | Value | Notes |
|--------|-------|-------|
| **Total Tables** | 4 | users, components, cart, saved_builds |
| **Total Rows** | 30+ | 2 users + 28 components + variable |
| **Primary Keys** | 4 | INT AUTO_INCREMENT |
| **Foreign Keys** | 2 | component_id, userid |
| **Indexes** | 8+ | For performance optimization |
| **Normalization** | 3NF | Third Normal Form |
| **Relationships** | 3 | 2x 1:N from USERS, 1x N:1 to COMPONENTS |
| **Data Types** | 5 | INT, VARCHAR, TIMESTAMP, JSON |
| **Storage Engine** | InnoDB | Supports transactions & FK |

---

## Query Performance Characteristics

```
Common Queries & Performance:

1. Get Components by Category
   SELECT * FROM components WHERE category='CPU'
   ├─ Execution: O(log n) with INDEX on category
   ├─ Rows: ~4 per category
   └─ Time: < 1ms

2. Get User's Cart
   SELECT c.*, comp.name FROM cart c 
   JOIN components comp ON c.component_id = comp.id
   WHERE c.userid = 1
   ├─ Execution: O(log n) with FK index
   ├─ Rows: Variable (typically 1-10)
   └─ Time: < 5ms

3. Get Component by ID (Direct Lookup)
   SELECT * FROM components WHERE id = 5
   ├─ Execution: O(1) with PRIMARY KEY
   ├─ Rows: 1
   └─ Time: < 1ms

4. Find Cheapest Component in Category
   SELECT * FROM components 
   WHERE category='CPU' 
   ORDER BY price ASC LIMIT 1
   ├─ Execution: O(n) but typically fast
   ├─ Rows: 1
   └─ Time: < 5ms (could optimize with price index)
```

---

## Constraints & Integrity

### Entity Integrity
- ✓ Each table has a PRIMARY KEY (UNIQUE + NOT NULL)
- ✓ No duplicate user IDs, component IDs, or cart IDs

### Referential Integrity
- ✓ CART.component_id must exist in COMPONENTS.id
- ✓ SAVED_BUILDS.userid must exist in USERS.id
- ✓ ON DELETE CASCADE ensures consistency

### Domain Integrity
- ✓ VARCHAR columns have length limits
- ✓ INT columns store numbers only
- ✓ TIMESTAMP auto-updates
- ✓ NOT NULL constraints on critical fields

### User-Defined Integrity
- ✓ UNIQUE constraint on username (no duplicates)
- ✓ Price values are positive integers
- ✓ Categories from fixed list

---

## Scalability Notes

✓ **Horizontal Scaling**: Can add more components without schema changes  
✓ **Vertical Scaling**: Can handle millions of users with proper indexing  
✓ **Performance**: O(log n) lookups on indexed columns  
✓ **Storage**: Minimal storage (typical database < 1GB for 1M users)  
✓ **Concurrency**: InnoDB supports ACID transactions  

---

## Security Considerations

⚠️ **Current Demo Level** (For Educational Use):
- Passwords stored as plaintext
- No encryption
- No audit logging
- Basic authentication only

**Production Recommendations**:
1. Hash passwords with bcrypt (cost=12)
2. Add roles table (admin, user, moderator)
3. Implement audit logging
4. Add session management table
5. Encrypt sensitive columns
6. Implement row-level security
7. Add backup/recovery procedures

---

## Summary for Presentation

**Key Points to Highlight**:

1. **Simple Yet Effective**: 4 tables with clear responsibilities
2. **Properly Normalized**: 3NF - eliminates data redundancy
3. **Scalable Architecture**: Can grow from 2 users to millions
4. **Data Integrity**: Foreign keys prevent invalid data
5. **Real Database**: MySQL (industry standard)
6. **Optimized Queries**: Proper indexing for fast lookups
7. **Flexible Design**: JSON column for complex build data
8. **Educational Value**: Demonstrates core DB concepts

---

**Created**: February 4, 2026  
**For**: Professor Presentation  
**Project**: PC Recommendation System  
**Status**: Production Ready (Demo)
