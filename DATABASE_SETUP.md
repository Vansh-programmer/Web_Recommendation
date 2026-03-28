# PC Recommendation System - Database Setup Complete ✓

##  Database Successfully Created!

Your PC Recommendation System is now connected to a MySQL database instead of sample data.

### Database Details

**Database Name:** `pc`

**Tables Created:**
1. **users** - User account information
2. **components** - PC components catalog
3. **cart** - Shopping cart items
4. **saved_builds** - Saved PC builds

### Database User Credentials

```
Username: pcapp
Password: pcapp123
Database: pc
Host: localhost
```

### Sample Data Loaded

- **28 Components** across 7 categories:
  - CPU: 4 processors
  - GPU: 4 graphics cards
  - Motherboard: 4 motherboards
  - RAM: 4 memory modules
  - Storage: 4 storage devices
  - PSU: 4 power supplies
  - Case: 4 computer cases

- **2 Sample Users** for testing:
  - Username: john_doe, Password: password123
  - Username: jane_smith, Password: secure456

### Categories in Database

| Category | Items |
|----------|-------|
| CPU | Ryzen 5, Intel i5, Ryzen 9, Intel i9 |
| GPU | RTX 3060, RTX 3080, GTX 1660S, RX 6700 |
| Motherboard | MSI B550, ASUS TUF B560, ROG STRIX Z690, MSI B950 |
| RAM | Corsair 16GB, Kingston 8GB, G.Skill 32GB, Corsair 64GB |
| Storage | Samsung NVMe, WD HDD, Samsung 2TB, Crucial P5 |
| PSU | Corsair 650W, Seasonic 850W, EVGA 1000W, Thermaltake 750W |
| Case | Cooler Master, NZXT H510, Corsair Crystal, Lian Li O11 |

### How to Run the Application

1. **Start the Flask app:**
   ```bash
   /home/vansh/Documents/Web-Devlopment/.venv/bin/python /home/vansh/Documents/Web-Devlopment/Web_Recommendation/app.py
   ```

2. **Access the application:**
   Open your browser and go to: `http://localhost:5000`

3. **Features Available:**
   - Browse PC components by category
   - Get smart recommendations based on budget and use case
   - Add components to cart
   - Save custom builds
   - User login/registration
   - Admin panel to add new components

### MySQL Queries to Verify Data

```sql
-- Check all tables
SHOW TABLES;

-- Count components
SELECT COUNT(*) FROM components;

-- View all components
SELECT id, name, category, price FROM components;

-- View users
SELECT username FROM users;

-- View cart items (if any)
SELECT * FROM cart;
```

### Troubleshooting

If you need to reset the database:

```bash
# Delete the database
sudo mysql -e "DROP DATABASE pc;"

# Run the setup again to recreate
# Tables and data will be recreated automatically
```

### Notes

- The application uses the dedicated `pcapp` user for database connections
- Root user is protected with socket authentication (more secure)
- All database operations fall back to sample data if connection fails
- Components can be managed through the admin dashboard
- Database design supports future expansion for user accounts and builds

---

**Status:** ✓ Database Ready | ✓ Flask App Running | ✓ Bootstrap UI Applied

Enjoy building your PC Recommendation System! 
