# Database Documentation Index

## 📚 Complete Database Documentation Set

This folder contains comprehensive database documentation for the PC Recommendation System project.

---

## 📄 Documents Available

### 1. **PROFESSOR_PRESENTATION.md** ⭐ START HERE
   - Complete ER Diagram (ASCII visual)
   - Relationship details with cardinality
   - Data flow diagrams
   - Perfect for professor presentation
   - **Best for**: Visual learners & presentations

### 2. **DATABASE_SCHEMA.md**
   - Detailed schema of all 4 tables
   - Column definitions with data types
   - Sample data examples
   - Statistics and metrics
   - **Best for**: Understanding table structure

### 3. **ER_DIAGRAM.md**
   - Complete SQL schema with all constraints
   - Detailed relationship matrix
   - Normalization explanation
   - Performance indexes
   - **Best for**: Developers & technical review

### 4. **DB_QUICK_REFERENCE.md**
   - Quick lookup table
   - Summary of all 4 tables
   - Quick SQL queries
   - Key statistics
   - **Best for**: Quick reference & studying

### 5. **DATABASE_SETUP.md**
   - MySQL setup instructions
   - Database initialization steps
   - Sample data loading
   - Connection details
   - **Best for**: Recreating the database

---

## 🗄️ Database Overview

| Item | Details |
|------|---------|
| **Database Name** | `pc` |
| **Tables** | 4 (users, components, cart, saved_builds) |
| **Total Records** | 30+ (2 users + 28 components + variable) |
| **Relationships** | 3 (1:N user→cart, 1:N user→builds, N:1 cart→components) |
| **Normalization** | 3NF (Third Normal Form) |
| **Primary Keys** | 4 |
| **Foreign Keys** | 2 |
| **Constraints** | UNIQUE username, NOT NULL fields, CASCADE deletes |

---

## 📊 4 Tables at a Glance

```
1. USERS (2 records)
   ├─ id, username, password, created_at
   └─ Relationships: cart items, saved builds

2. COMPONENTS (28 records)
   ├─ id, name, category, socket, price, image, created_at
   └─ Categories: CPU, GPU, Motherboard, RAM, Storage, PSU, Case

3. CART (Variable)
   ├─ id, userid, component_id, quantity, added_at
   └─ FK: component_id → components.id

4. SAVED_BUILDS (Variable)
   ├─ id, userid, usecase, total_price, build_data (JSON), created_at
   └─ FK: userid → users.id
```

---

## 🔗 Relationships

```
USERS (1) ──→ (N) CART
        └──→ (N) SAVED_BUILDS

COMPONENTS (1) ──→ (N) CART
```

---

## 🎯 Which Document to Use

### For Professor Presentation
→ **Read**: `PROFESSOR_PRESENTATION.md`  
→ Shows: ASCII ER diagram, relationships, data flow  
→ Best for: Visual explanation in class

### For Database Design Understanding
→ **Read**: `DATABASE_SCHEMA.md`  
→ Shows: All table structures with examples  
→ Best for: Understanding what data is stored

### For Technical Implementation
→ **Read**: `ER_DIAGRAM.md`  
→ Shows: Complete SQL, constraints, normalization  
→ Best for: Implementing or recreating database

### For Quick Lookup
→ **Read**: `DB_QUICK_REFERENCE.md`  
→ Shows: Summary tables and sample queries  
→ Best for: During study or quick reference

### To Recreate Database
→ **Read**: `DATABASE_SETUP.md`  
→ Shows: Step-by-step setup instructions  
→ Best for: Setting up on new machine

---

## 💾 Connection Details

```
Host:     localhost
Port:     3306
Database: pc
User:     pcapp
Password: pcapp123
Engine:   InnoDB
Charset:  utf8mb4
```

---

## ✨ Key Features

✓ Properly normalized (3NF)  
✓ Referential integrity with foreign keys  
✓ Sample data ready (28 components)  
✓ Scalable design  
✓ Optimized with indexes  
✓ JSON support for complex data  
✓ Cascading deletes for consistency  

---

## 🎓 Learning Path

1. **Start**: Read `DB_QUICK_REFERENCE.md` (5 min)
   - Get quick overview of all tables

2. **Then**: Read `PROFESSOR_PRESENTATION.md` (10 min)
   - Understand relationships and ERD

3. **Deep Dive**: Read `DATABASE_SCHEMA.md` (15 min)
   - Learn all column definitions and sample data

4. **Technical**: Read `ER_DIAGRAM.md` (15 min)
   - See SQL code and constraints

5. **Practice**: Follow `DATABASE_SETUP.md` (20 min)
   - Recreate database on your own

---

## 📝 Example Queries

### Browse Components
```sql
SELECT * FROM components WHERE category = 'CPU' ORDER BY price;
```

### Get User's Cart
```sql
SELECT c.*, comp.name FROM cart c 
JOIN components comp ON c.component_id = comp.id 
WHERE c.userid = 1;
```

### Count by Category
```sql
SELECT category, COUNT(*) as count FROM components GROUP BY category;
```

### Get Saved Builds
```sql
SELECT id, usecase, total_price FROM saved_builds WHERE userid = 1;
```

---

## 🚀 Next Steps

1. **Present to Professor**: Use `PROFESSOR_PRESENTATION.md`
2. **Create ER Diagram**: Reference diagrams in documents
3. **Implement Features**: Refer to `ER_DIAGRAM.md`
4. **Deploy**: Follow `DATABASE_SETUP.md`

---

## 📞 Quick Info

**Database**: MySQL 8.0+  
**Status**: Ready for production demo  
**Data**: Sample data included (28 components)  
**Users**: 2 test accounts  
**Last Updated**: February 4, 2026  

---

## 📖 How to Read These Documents

- **PROFESSOR_PRESENTATION.md** - Best visual ER diagram
- **DATABASE_SCHEMA.md** - Best for table details
- **ER_DIAGRAM.md** - Best for SQL code
- **DB_QUICK_REFERENCE.md** - Best for quick lookup
- **DATABASE_SETUP.md** - Best for setup instructions

**Start with PROFESSOR_PRESENTATION.md for best understanding!**

---

Generated for: PC Recommendation System Project  
Version: 1.0  
Date: February 4, 2026
