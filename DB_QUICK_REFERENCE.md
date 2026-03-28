# Quick Database Reference Sheet

## 4 Tables, Simple Structure

### USERS
```
id (PK) | username | password | created_at
   1    | john_doe | pass123  | timestamp
   2    | jane_smith | pass456 | timestamp
```

### COMPONENTS (28 Total)
```
id | name              | category    | socket   | price
1  | Ryzen 5 5600X     | CPU         | AM4      | 15000
2  | Intel i5-11400    | CPU         | LGA1200  | 14000
5  | GeForce RTX 3060  | GPU         | -        | 25000
10 | 16GB DDR4 RAM     | RAM         | -        | 5000
15 | B550 Pro          | Motherboard | AM4      | 12000
20 | 512GB SSD         | Storage     | -        | 4000
25 | 650W PSU          | PSU         | -        | 6000
28 | Gaming Case       | Case        | -        | 3000
... (28 total items across 7 categories)
```

### CART
```
id | userid | component_id | quantity | added_at
1  | 1      | 1            | 1        | timestamp
2  | 1      | 5            | 1        | timestamp
3  | 1      | 10           | 2        | timestamp
```

### SAVED_BUILDS
```
id | userid | usecase | total_price | build_data (JSON) | created_at
1  | 1      | gaming  | 152000      | {...}             | timestamp
2  | 2      | office  | 85000       | {...}             | timestamp
```

---

## Entity Relationship (Simple)

```
USERS (1) ──→ (N) CART
         └──→ (N) SAVED_BUILDS

COMPONENTS (1) ──→ (N) CART
```

---

## Categories (7)
- CPU (4 models)
- GPU (4 models)  
- Motherboard (4 models)
- RAM (4 models)
- Storage (4 models)
- PSU (4 models)
- Case (4 models)

---

## Foreign Keys

| From | To | Column |
|------|----|---------| 
| CART | COMPONENTS | component_id → id |
| CART | USERS | userid (implicit) |
| SAVED_BUILDS | USERS | userid → id |

---

## Key Statistics

| Table | Rows | PK | Indexes |
|-------|------|----| --------|
| USERS | 2 | id | id, username (UNIQUE) |
| COMPONENTS | 28 | id | id, category |
| CART | Variable | id | id, userid |
| SAVED_BUILDS | Variable | id | id, userid |

---

## Key Points for Professor

✓ **Well-Structured**: 4 tables with clear relationships  
✓ **Normalized**: 3NF (Third Normal Form)  
✓ **Scalable**: Can handle unlimited users and builds  
✓ **Real Database**: MySQL with proper constraints  
✓ **Sample Data**: 28 components ready for demo  

---

## Quick SQL

```sql
-- Show all components in a category
SELECT * FROM components WHERE category = 'CPU';

-- Get user's shopping cart
SELECT c.*, comp.name FROM cart c 
JOIN components comp ON c.component_id = comp.id 
WHERE c.userid = 1;

-- Count components per category
SELECT category, COUNT(*) FROM components GROUP BY category;

-- Get user's saved builds
SELECT * FROM saved_builds WHERE userid = 1;
```

---

Database: **pc** | User: **pcapp** | Host: **localhost**
