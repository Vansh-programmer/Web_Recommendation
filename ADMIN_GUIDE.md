# Admin Panel Documentation

##  Admin Features - Component Management

Your PC Recommendation System now includes a full-featured admin panel to manage PC components.

### How to Access Admin Panel

1. **From Dashboard:**
   - Click the " Admin" link in the top navigation bar
   - Or go to: `http://localhost:5000/admin/login`

2. **Login Credentials:**
   - Username: `admin`
   - Password: `admin123`

### Admin Features

#### 1. **View All Components**
   - See all 28 components in the database
   - Components are sorted by category and name
   - View component details:
     - Component Name
     - Category (CPU, GPU, Motherboard, RAM, Storage, PSU, Case)
     - Socket/Compatibility
     - Price (₹)

#### 2. **Add New Component**
   - Fill in the "Add New Component" form
   - Fields:
     - **Component Name**: e.g., "Intel Core i9-12900K"
     - **Category**: Select from dropdown
     - **Socket/Compatibility**: Optional (e.g., "LGA1700")
     - **Price**: Cost in rupees
     - **Image**: Optional image file

#### 3. **Update Component**
   - Click "Edit" button on any component
   - Modify any field except the ID
   - Update is immediate

#### 4. **Delete Component**
   - Click "Delete" button
   - Confirm deletion
   - Component is permanently removed from database

### Admin Panel Layout

```
Navigation Bar
├── Admin Panel (Logo)
├── Add Component (Link to form)
├── User Dashboard (Go back to user view)
└── Logout

Main Content
├── Add Component Form (Left)
└── Components List (Right)
    ├── Search/View all components
    ├── Edit button (per component)
    ├── Delete button (per component)
    └── Statistics (Total components count)
```

### Database Operations

All admin operations are directly saved to the MySQL database:

- **Add**: `INSERT INTO components`
- **Update**: `UPDATE components`
- **Delete**: `DELETE FROM components`

### Security Notes

-  Admin login uses hardcoded credentials (for demo purposes)
-  Admin panel requires login to access management features
-  Only authenticated admins can modify components
-  All operations are logged in Flask debug output

### Common Tasks

**Add a new GPU component:**
1. Click "Add Component"
2. Name: "NVIDIA GeForce RTX 4090"
3. Category: "GPU"
4. Socket: Leave empty
5. Price: "85000"
6. Click "Add Component"

**Update component price:**
1. Find component in list
2. Click "Edit"
3. Change price value
4. Click "Update"

**Remove discontinued component:**
1. Find component in list
2. Click "Delete"
3. Confirm deletion

### Component Database Schema

```sql
CREATE TABLE components (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,          -- Component name
    category VARCHAR(50) NOT NULL,       -- CPU, GPU, etc.
    socket VARCHAR(50),                  -- Socket/compatibility
    price INT NOT NULL,                  -- Price in rupees
    image VARCHAR(100),                  -- Image filename
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### Admin Routes

| Route | Method | Purpose |
|-------|--------|---------|
| `/admin/login` | GET/POST | Admin login page |
| `/admin/components` | GET | View and manage components |
| `/admin/add_component` | POST | Add new component |
| `/admin/update_component/<id>` | POST | Update component |
| `/admin/delete_component/<id>` | POST | Delete component |
| `/admin/logout` | GET | Logout from admin panel |

### Troubleshooting

**Can't login?**
- Username: `admin`
- Password: `admin123`
- Check that Flask app is running
- Try clearing browser cookies

**Component not showing up?**
- Refresh the browser
- Check database with: `SELECT COUNT(*) FROM components;`
- Ensure you're logged in as admin

**Price not updating?**
- Try editing again
- Check Flask console for errors
- Verify MySQL connection is active

---

**Admin Panel Ready!** 

You can now fully manage your PC components catalog through the web interface.
