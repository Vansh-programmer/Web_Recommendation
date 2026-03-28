#!/usr/bin/env python3
"""
Database Setup Script for PC Recommendation System
This script creates the MySQL database and tables with sample data
"""

import os
import sys
from pathlib import Path
import mimetypes

try:
    import mysql.connector
    from mysql.connector import Error
except ImportError:
    print("Missing dependency: mysql-connector-python")
    print("Install dependencies and retry:")
    print("  python3 -m pip install -r requirements.txt")
    sys.exit(1)


IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".avif", ".gif", ".svg")


def _resolve_image_path(uploads_dir, image_name):
    direct_path = uploads_dir / image_name
    if direct_path.exists() and direct_path.is_file():
        return direct_path

    stem = Path(image_name).stem
    for extension in IMAGE_EXTENSIONS:
        candidate = uploads_dir / f"{stem}{extension}"
        if candidate.exists() and candidate.is_file():
            return candidate

    return None


def migrate_images_from_uploads(cursor, uploads_dir):
    if not uploads_dir.exists():
        return 0, 0

    cursor.execute(
        """
        SELECT id, image
        FROM components
        WHERE (image_data IS NULL OR OCTET_LENGTH(image_data) = 0)
          AND image IS NOT NULL
          AND image <> ''
        """
    )
    rows = cursor.fetchall()

    migrated_count = 0
    missing_count = 0
    for component_id, image_name in rows:
        image_path = _resolve_image_path(uploads_dir, image_name)
        if image_path is None:
            missing_count += 1
            continue

        with open(image_path, "rb") as image_file:
            image_bytes = image_file.read()

        mime_type, _ = mimetypes.guess_type(image_path.name)
        mime_type = mime_type or "application/octet-stream"

        cursor.execute(
            "UPDATE components SET image_data=%s, image_mime=%s WHERE id=%s",
            (image_bytes, mime_type, component_id),
        )
        migrated_count += 1

    return migrated_count, missing_count

def create_database():
    """Create database and tables"""
    try:
        db_host = os.getenv("DB_HOST", "localhost")
        db_port = int(os.getenv("DB_PORT", "3306"))
        db_admin_user = os.getenv("DB_ADMIN_USER")
        db_admin_password = os.getenv("DB_ADMIN_PASSWORD", "")
        app_db_user = os.getenv("APP_DB_USER", "pcapp")
        app_db_password = os.getenv("APP_DB_PASSWORD", "jaat")

        credential_attempts = []
        if db_admin_user:
            credential_attempts.append((db_admin_user, db_admin_password))
        else:
            credential_attempts.append(("root", db_admin_password))
            credential_attempts.append((app_db_user, app_db_password))

        connection = None
        connected_user = None
        last_error = None
        attempted_users = []
        for candidate_user, candidate_password in credential_attempts:
            attempted_users.append(candidate_user)
            try:
                connection = mysql.connector.connect(
                    host=db_host,
                    user=candidate_user,
                    password=candidate_password,
                    port=db_port
                )
                connected_user = candidate_user
                break
            except Error as connect_error:
                last_error = connect_error

        if connection is None:
            raise last_error
        
        cursor = connection.cursor()
        
        # Create database
        print(" Creating database 'pc'...")
        cursor.execute("CREATE DATABASE IF NOT EXISTS pc")
        print(" Database created/already exists")
        
        # Switch to the new database
        cursor.execute("USE pc")

        if connected_user == "root":
            cursor.execute(
                f"CREATE USER IF NOT EXISTS '{app_db_user}'@'localhost' IDENTIFIED BY %s",
                (app_db_password,)
            )
            cursor.execute(
                f"ALTER USER '{app_db_user}'@'localhost' IDENTIFIED BY %s",
                (app_db_password,)
            )
            cursor.execute(f"GRANT ALL PRIVILEGES ON pc.* TO '{app_db_user}'@'localhost'")
            cursor.execute("FLUSH PRIVILEGES")
        
        # Create users table
        print(" Creating 'users' table...")
        create_users_table = """
        CREATE TABLE IF NOT EXISTS users (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(50) UNIQUE NOT NULL,
            password VARCHAR(100) NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_users_table)
        print(" Users table created")
        
        # Create components table
        print(" Creating 'components' table...")
        create_components_table = """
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
        )
        """
        cursor.execute(create_components_table)
        cursor.execute("ALTER TABLE components ADD COLUMN IF NOT EXISTS image_data LONGBLOB")
        cursor.execute("ALTER TABLE components ADD COLUMN IF NOT EXISTS image_mime VARCHAR(100)")
        print("Components table created")
        
        # Create cart table
        print("Creating 'cart' table...")
        create_cart_table = """
        CREATE TABLE IF NOT EXISTS cart (
            id INT AUTO_INCREMENT PRIMARY KEY,
            userid INT NOT NULL,
            component_id INT NOT NULL,
            quantity INT DEFAULT 1,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (component_id) REFERENCES components(id) ON DELETE CASCADE
        )
        """
        cursor.execute(create_cart_table)
        print("Cart table created")
        
        # Create saved_builds table
        print("Creating 'saved_builds' table...")
        create_builds_table = """
        CREATE TABLE IF NOT EXISTS saved_builds (
            id INT AUTO_INCREMENT PRIMARY KEY,
            userid INT NOT NULL,
            usecase VARCHAR(50),
            total_price INT,
            build_data JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cursor.execute(create_builds_table)
        print(" Saved builds table created")
        
        # Insert sample components
        print(" Inserting sample components...")
        components_data = [
    # --- CPUs ---
    # AM4 Socket
    ('Ryzen 3 3100', 'CPU', 'AM4', 6500, 'ryzen3_3100.svg'),
    ('Ryzen 3 3300X', 'CPU', 'AM4', 7500, 'ryzen3_3300x.svg'),
    ('Ryzen 3 4100', 'CPU', 'AM4', 5500, 'ryzen3_4100.svg'),
    ('Ryzen 5 3600', 'CPU', 'AM4', 8500, 'ryzen5_3600.svg'),
    ('Ryzen 5 3600X', 'CPU', 'AM4', 9500, 'ryzen5_3600x.svg'),
    ('Ryzen 5 4500', 'CPU', 'AM4', 7000, 'ryzen5_4500.svg'),
    ('Ryzen 5 4600G', 'CPU', 'AM4', 8500, 'ryzen5_4600g.svg'),
    ('Ryzen 5 5500', 'CPU', 'AM4', 9000, 'ryzen5_5500.svg'),
    ('Ryzen 5 5600', 'CPU', 'AM4', 13000, 'ryzen5_5600.svg'),
    ('Ryzen 5 5600G', 'CPU', 'AM4', 12500, 'ryzen5_5600g.svg'),
    ('Ryzen 5 5600X', 'CPU', 'AM4', 15000, 'ryzen5_5600x.svg'),
    ('Ryzen 7 3700X', 'CPU', 'AM4', 18000, 'ryzen7_3700x.svg'),
    ('Ryzen 7 3800X', 'CPU', 'AM4', 20000, 'ryzen7_3800x.svg'),
    ('Ryzen 7 5700', 'CPU', 'AM4', 17000, 'ryzen7_5700.svg'),
    ('Ryzen 7 5700G', 'CPU', 'AM4', 18500, 'ryzen7_5700g.svg'),
    ('Ryzen 7 5700X', 'CPU', 'AM4', 19000, 'ryzen7_5700x.svg'),
    ('Ryzen 7 5700X3D', 'CPU', 'AM4', 22000, 'ryzen7_5700x3d.svg'),
    ('Ryzen 7 5800X', 'CPU', 'AM4', 21000, 'ryzen7_5800x.svg'),
    ('Ryzen 7 5800X3D', 'CPU', 'AM4', 28000, 'ryzen7_5800x3d.svg'),
    ('Ryzen 9 3900X', 'CPU', 'AM4', 30000, 'ryzen9_3900x.svg'),
    ('Ryzen 9 3950X', 'CPU', 'AM4', 38000, 'ryzen9_3950x.svg'),
    ('Ryzen 9 5900X', 'CPU', 'AM4', 35000, 'ryzen9_5900x.svg'),
    ('Ryzen 9 5950X', 'CPU', 'AM4', 45000, 'ryzen9_5950x.svg'),
    
    # AM5 Socket
    ('Ryzen 5 7500F', 'CPU', 'AM5', 16000, 'ryzen5_7500f.svg'),
    ('Ryzen 5 7600', 'CPU', 'AM5', 19000, 'ryzen5_7600.svg'),
    ('Ryzen 5 7600X', 'CPU', 'AM5', 21000, 'ryzen5_7600x.svg'),
    ('Ryzen 5 8500G', 'CPU', 'AM5', 18000, 'ryzen5_8500g.svg'),
    ('Ryzen 5 8600G', 'CPU', 'AM5', 22000, 'ryzen5_8600g.svg'),
    ('Ryzen 5 9600X', 'CPU', 'AM5', 25000, 'ryzen5_9600x.svg'),
    ('Ryzen 7 7700', 'CPU', 'AM5', 28000, 'ryzen7_7700.svg'),
    ('Ryzen 7 7700X', 'CPU', 'AM5', 30000, 'ryzen7_7700x.svg'),
    ('Ryzen 7 7800X3D', 'CPU', 'AM5', 38000, 'ryzen7_7800x3d.svg'),
    ('Ryzen 7 8700G', 'CPU', 'AM5', 31000, 'ryzen7_8700g.svg'),
    ('Ryzen 7 9700X', 'CPU', 'AM5', 35000, 'ryzen7_9700x.svg'),
    ('Ryzen 9 7900', 'CPU', 'AM5', 39000, 'ryzen9_7900.svg'),
    ('Ryzen 9 7900X', 'CPU', 'AM5', 42000, 'ryzen9_7900x.svg'),
    ('Ryzen 9 7900X3D', 'CPU', 'AM5', 45000, 'ryzen9_7900x3d.svg'),
    ('Ryzen 9 7950X', 'CPU', 'AM5', 52000, 'ryzen9_7950x.svg'),
    ('Ryzen 9 7950X3D', 'CPU', 'AM5', 58000, 'ryzen9_7950x3d.svg'),
    ('Ryzen 9 9900X', 'CPU', 'AM5', 48000, 'ryzen9_9900x.svg'),
    ('Ryzen 9 9950X', 'CPU', 'AM5', 62000, 'ryzen9_9950x.svg'),

    # LGA1200 Socket
    ('Core i3-10100', 'CPU', 'LGA1200', 8000, 'i3_10100.svg'),
    ('Core i3-10100F', 'CPU', 'LGA1200', 6500, 'i3_10100f.svg'),
    ('Core i3-10105', 'CPU', 'LGA1200', 8500, 'i3_10105.svg'),
    ('Core i3-10105F', 'CPU', 'LGA1200', 7000, 'i3_10105f.svg'),
    ('Core i5-10400', 'CPU', 'LGA1200', 12000, 'i5_10400.svg'),
    ('Core i5-10400F', 'CPU', 'LGA1200', 10500, 'i5_10400f.svg'),
    ('Core i5-10600K', 'CPU', 'LGA1200', 16000, 'i5_10600k.svg'),
    ('Core i5-11400', 'CPU', 'LGA1200', 14000, 'i5_11400.svg'),
    ('Core i5-11400F', 'CPU', 'LGA1200', 12500, 'i5_11400f.svg'),
    ('Core i5-11600K', 'CPU', 'LGA1200', 18000, 'i5_11600k.svg'),
    ('Core i7-10700K', 'CPU', 'LGA1200', 22000, 'i7_10700k.svg'),
    ('Core i7-11700K', 'CPU', 'LGA1200', 25000, 'i7_11700k.svg'),
    ('Core i9-10900K', 'CPU', 'LGA1200', 32000, 'i9_10900k.svg'),
    ('Core i9-11900K', 'CPU', 'LGA1200', 35000, 'i9_11900k.svg'),

    # LGA1700 Socket
    ('Core i3-12100', 'CPU', 'LGA1700', 11000, 'i3_12100.svg'),
    ('Core i3-12100F', 'CPU', 'LGA1700', 9000, 'i3_12100f.svg'),
    ('Core i3-13100', 'CPU', 'LGA1700', 13000, 'i3_13100.svg'),
    ('Core i3-13100F', 'CPU', 'LGA1700', 11000, 'i3_13100f.svg'),
    ('Core i5-12400', 'CPU', 'LGA1700', 16000, 'i5_12400.svg'),
    ('Core i5-12400F', 'CPU', 'LGA1700', 14000, 'i5_12400f.svg'),
    ('Core i5-12600K', 'CPU', 'LGA1700', 22000, 'i5_12600k.svg'),
    ('Core i5-12600KF', 'CPU', 'LGA1700', 20000, 'i5_12600kf.svg'),
    ('Core i5-13400', 'CPU', 'LGA1700', 20000, 'i5_13400.svg'),
    ('Core i5-13400F', 'CPU', 'LGA1700', 18000, 'i5_13400f.svg'),
    ('Core i5-13600K', 'CPU', 'LGA1700', 28000, 'i5_13600k.svg'),
    ('Core i5-13600KF', 'CPU', 'LGA1700', 26000, 'i5_13600kf.svg'),
    ('Core i5-14400', 'CPU', 'LGA1700', 21000, 'i5_14400.svg'),
    ('Core i5-14400F', 'CPU', 'LGA1700', 19000, 'i5_14400f.svg'),
    ('Core i5-14600K', 'CPU', 'LGA1700', 29000, 'i5_14600k.svg'),
    ('Core i5-14600KF', 'CPU', 'LGA1700', 27000, 'i5_14600kf.svg'),
    ('Core i7-12700K', 'CPU', 'LGA1700', 30000, 'i7_12700k.svg'),
    ('Core i7-12700KF', 'CPU', 'LGA1700', 28000, 'i7_12700kf.svg'),
    ('Core i7-13700K', 'CPU', 'LGA1700', 38000, 'i7_13700k.svg'),
    ('Core i7-13700KF', 'CPU', 'LGA1700', 36000, 'i7_13700kf.svg'),
    ('Core i7-14700K', 'CPU', 'LGA1700', 40000, 'i7_14700k.svg'),
    ('Core i7-14700KF', 'CPU', 'LGA1700', 38000, 'i7_14700kf.svg'),
    ('Core i9-12900K', 'CPU', 'LGA1700', 45000, 'i9_12900k.svg'),
    ('Core i9-12900KF', 'CPU', 'LGA1700', 43000, 'i9_12900kf.svg'),
    ('Core i9-13900K', 'CPU', 'LGA1700', 55000, 'i9_13900k.svg'),
    ('Core i9-13900KF', 'CPU', 'LGA1700', 53000, 'i9_13900kf.svg'),
    ('Core i9-14900K', 'CPU', 'LGA1700', 58000, 'i9_14900k.svg'),
    ('Core i9-14900KF', 'CPU', 'LGA1700', 56000, 'i9_14900kf.svg'),

    # --- MOTHERBOARDS ---
    # AM4
    ('ASUS Prime A320M-K', 'Motherboard', 'AM4', 4000, 'asus_a320m_k.svg'),
    ('Gigabyte GA-A320M', 'Motherboard', 'AM4', 4200, 'gigabyte_a320m.svg'),
    ('MSI A320M-A PRO', 'Motherboard', 'AM4', 4100, 'msi_a320m_pro.svg'),
    ('ASUS Prime B450M-A', 'Motherboard', 'AM4', 6500, 'asus_b450m_a.svg'),
    ('MSI B450 TOMAHAWK MAX', 'Motherboard', 'AM4', 9000, 'msi_b450_tomahawk.svg'),
    ('Gigabyte B450M DS3H', 'Motherboard', 'AM4', 6000, 'gigabyte_b450m_ds3h.svg'),
    ('ASRock B450 Steel Legend', 'Motherboard', 'AM4', 8500, 'asrock_b450_steel.svg'),
    ('ASUS TUF B550M-PLUS', 'Motherboard', 'AM4', 12000, 'asus_tuf_b550m.svg'),
    ('MSI MAG B550M MORTAR', 'Motherboard', 'AM4', 13000, 'msi_b550m_mortar.svg'),
    ('Gigabyte B550M AORUS ELITE', 'Motherboard', 'AM4', 11000, 'gigabyte_b550m_aorus.svg'),
    ('ASRock B550M Pro4', 'Motherboard', 'AM4', 9500, 'asrock_b550m_pro4.svg'),
    ('ASUS ROG Strix B550-F', 'Motherboard', 'AM4', 16000, 'asus_rog_b550f.svg'),
    ('MSI MAG B550 TOMAHAWK', 'Motherboard', 'AM4', 15000, 'msi_b550_tomahawk.svg'),
    ('Gigabyte B550 AORUS PRO', 'Motherboard', 'AM4', 15500, 'gigabyte_b550_aorus.svg'),
    ('NZXT N7 B550', 'Motherboard', 'AM4', 20000, 'nzxt_n7_b550.svg'),
    ('ASUS TUF Gaming X570-Plus', 'Motherboard', 'AM4', 18000, 'asus_tuf_x570.svg'),
    ('MSI MAG X570 TOMAHAWK', 'Motherboard', 'AM4', 21000, 'msi_x570_tomahawk.svg'),
    ('Gigabyte X570 AORUS ELITE', 'Motherboard', 'AM4', 19000, 'gigabyte_x570_aorus.svg'),
    ('ASRock X570 Taichi', 'Motherboard', 'AM4', 26000, 'asrock_x570_taichi.svg'),
    
    # AM5
    ('ASUS Prime A620M-A', 'Motherboard', 'AM5', 9000, 'asus_a620m_a.svg'),
    ('Gigabyte A620M S2H', 'Motherboard', 'AM5', 8500, 'gigabyte_a620m_s2h.svg'),
    ('MSI PRO A620M-E', 'Motherboard', 'AM5', 8800, 'msi_a620m_e.svg'),
    ('ASUS TUF Gaming B650M-PLUS', 'Motherboard', 'AM5', 17000, 'asus_tuf_b650m.svg'),
    ('MSI MAG B650M MORTAR', 'Motherboard', 'AM5', 18000, 'msi_b650m_mortar.svg'),
    ('Gigabyte B650M AORUS ELITE', 'Motherboard', 'AM5', 16500, 'gigabyte_b650m_aorus.svg'),
    ('ASUS ROG Strix B650-A', 'Motherboard', 'AM5', 22000, 'asus_rog_b650a.svg'),
    ('MSI MAG B650 TOMAHAWK', 'Motherboard', 'AM5', 20000, 'msi_b650_tomahawk.svg'),
    ('Gigabyte B650 AORUS ELITE AX', 'Motherboard', 'AM5', 21000, 'gigabyte_b650_aorus_ax.svg'),
    ('ASRock B650E Steel Legend', 'Motherboard', 'AM5', 24000, 'asrock_b650e_steel.svg'),
    ('ASUS TUF Gaming X670E-PLUS', 'Motherboard', 'AM5', 28000, 'asus_tuf_x670e.svg'),
    ('MSI PRO X670-P', 'Motherboard', 'AM5', 25000, 'msi_pro_x670p.svg'),
    ('Gigabyte X670 AORUS ELITE AX', 'Motherboard', 'AM5', 27000, 'gigabyte_x670_aorus.svg'),
    ('ASUS ROG Crosshair X670E Hero', 'Motherboard', 'AM5', 55000, 'asus_rog_x670e.svg'),
    ('MSI MEG X670E GODLIKE', 'Motherboard', 'AM5', 90000, 'msi_x670e_godlike.svg'),
    ('ASRock X670E Taichi', 'Motherboard', 'AM5', 48000, 'asrock_x670e_taichi.svg'),

    # LGA1200
    ('ASUS Prime H410M-E', 'Motherboard', 'LGA1200', 5000, 'asus_h410m_e.svg'),
    ('MSI H410M-A PRO', 'Motherboard', 'LGA1200', 5200, 'msi_h410m_pro.svg'),
    ('Gigabyte H410M S2H', 'Motherboard', 'LGA1200', 5100, 'gigabyte_h410m_s2h.svg'),
    ('ASUS TUF Gaming B460M-PLUS', 'Motherboard', 'LGA1200', 8000, 'asus_tuf_b460m.svg'),
    ('MSI MAG B460M MORTAR', 'Motherboard', 'LGA1200', 8500, 'msi_b460m_mortar.svg'),
    ('ASUS ROG Strix Z490-E', 'Motherboard', 'LGA1200', 22000, 'asus_rog_z490e.svg'),
    ('MSI MPG Z490 GAMING EDGE', 'Motherboard', 'LGA1200', 18000, 'msi_z490_edge.svg'),
    ('ASUS Prime H510M-A', 'Motherboard', 'LGA1200', 6000, 'asus_h510m_a.svg'),
    ('Gigabyte H510M H', 'Motherboard', 'LGA1200', 5800, 'gigabyte_h510m_h.svg'),
    ('ASUS TUF Gaming B560M-PLUS', 'Motherboard', 'LGA1200', 11000, 'asus_tuf_b560m.svg'),
    ('MSI MAG B560 TOMAHAWK', 'Motherboard', 'LGA1200', 14000, 'msi_b560_tomahawk.svg'),
    ('Gigabyte B560 AORUS PRO', 'Motherboard', 'LGA1200', 15000, 'gigabyte_b560_aorus.svg'),
    ('ASUS ROG Strix Z590-E', 'Motherboard', 'LGA1200', 28000, 'asus_rog_z590e.svg'),
    ('MSI MPG Z590 GAMING CARBON', 'Motherboard', 'LGA1200', 25000, 'msi_z590_carbon.svg'),

    # LGA1700
    ('ASUS Prime H610M-A', 'Motherboard', 'LGA1700', 8000, 'asus_h610m_a.svg'),
    ('MSI PRO H610M-G', 'Motherboard', 'LGA1700', 7500, 'msi_h610m_g.svg'),
    ('Gigabyte H610M S2H', 'Motherboard', 'LGA1700', 7800, 'gigabyte_h610m_s2h.svg'),
    ('ASUS TUF Gaming B660M-PLUS', 'Motherboard', 'LGA1700', 14000, 'asus_tuf_b660m.svg'),
    ('MSI MAG B660M MORTAR', 'Motherboard', 'LGA1700', 15000, 'msi_b660m_mortar.svg'),
    ('Gigabyte B660M AORUS PRO', 'Motherboard', 'LGA1700', 14500, 'gigabyte_b660m_aorus.svg'),
    ('ASUS ROG Strix B660-A', 'Motherboard', 'LGA1700', 18000, 'asus_rog_b660a.svg'),
    ('MSI MAG B660 TOMAHAWK', 'Motherboard', 'LGA1700', 17000, 'msi_b660_tomahawk.svg'),
    ('ASUS TUF Gaming Z690-PLUS', 'Motherboard', 'LGA1700', 22000, 'asus_tuf_z690.svg'),
    ('MSI PRO Z690-A', 'Motherboard', 'LGA1700', 19000, 'msi_z690_a.svg'),
    ('Gigabyte Z690 AORUS ELITE', 'Motherboard', 'LGA1700', 21000, 'gigabyte_z690_aorus.svg'),
    ('ASUS ROG Strix Z690-E', 'Motherboard', 'LGA1700', 35000, 'asus_rog_z690e.svg'),
    ('MSI MPG Z690 CARBON', 'Motherboard', 'LGA1700', 32000, 'msi_z690_carbon.svg'),
    ('ASUS TUF Gaming B760M-PLUS', 'Motherboard', 'LGA1700', 16000, 'asus_tuf_b760m.svg'),
    ('MSI MAG B760M MORTAR', 'Motherboard', 'LGA1700', 17000, 'msi_b760m_mortar.svg'),
    ('Gigabyte B760M AORUS ELITE', 'Motherboard', 'LGA1700', 16500, 'gigabyte_b760m_aorus.svg'),
    ('ASUS ROG Strix B760-A', 'Motherboard', 'LGA1700', 21000, 'asus_rog_b760a.svg'),
    ('MSI MAG B760 TOMAHAWK', 'Motherboard', 'LGA1700', 19000, 'msi_b760_tomahawk.svg'),
    ('ASUS TUF Gaming Z790-PLUS', 'Motherboard', 'LGA1700', 26000, 'asus_tuf_z790.svg'),
    ('MSI PRO Z790-A', 'Motherboard', 'LGA1700', 23000, 'msi_z790_a.svg'),
    ('Gigabyte Z790 AORUS ELITE AX', 'Motherboard', 'LGA1700', 25000, 'gigabyte_z790_aorus.svg'),
    ('ASUS ROG Maximus Z790 Hero', 'Motherboard', 'LGA1700', 58000, 'asus_rog_z790_hero.svg'),
    ('MSI MEG Z790 ACE', 'Motherboard', 'LGA1700', 55000, 'msi_z790_ace.svg'),
    ('ASRock Z790 Taichi', 'Motherboard', 'LGA1700', 48000, 'asrock_z790_taichi.svg'),

    # --- GPUs ---
    # Nvidia 16 & 20 Series
    ('ASUS GTX 1650', 'GPU', '', 12000, 'asus_gtx1650.svg'),
    ('MSI GTX 1650', 'GPU', '', 11500, 'msi_gtx1650.svg'),
    ('Gigabyte GTX 1650', 'GPU', '', 11800, 'gigabyte_gtx1650.svg'),
    ('ASUS GTX 1660', 'GPU', '', 16000, 'asus_gtx1660.svg'),
    ('MSI GTX 1660', 'GPU', '', 15500, 'msi_gtx1660.svg'),
    ('ASUS GTX 1660 Super', 'GPU', '', 18000, 'asus_gtx1660s.svg'),
    ('MSI GTX 1660 Super', 'GPU', '', 17500, 'msi_gtx1660s.svg'),
    ('Gigabyte GTX 1660 Super', 'GPU', '', 17800, 'gigabyte_gtx1660s.svg'),
    ('Zotac GTX 1660 Super', 'GPU', '', 17000, 'zotac_gtx1660s.svg'),
    ('ASUS RTX 2060', 'GPU', '', 22000, 'asus_rtx2060.svg'),
    ('MSI RTX 2060', 'GPU', '', 21500, 'msi_rtx2060.svg'),
    ('Zotac RTX 2060', 'GPU', '', 21000, 'zotac_rtx2060.svg'),
    ('EVGA RTX 2060 Super', 'GPU', '', 25000, 'evga_rtx2060s.svg'),
    ('ASUS RTX 2070 Super', 'GPU', '', 30000, 'asus_rtx2070s.svg'),
    ('MSI RTX 2080 Super', 'GPU', '', 38000, 'msi_rtx2080s.svg'),
    ('ASUS RTX 2080 Ti', 'GPU', '', 45000, 'asus_rtx2080ti.svg'),

    # Nvidia 30 Series
    ('ASUS RTX 3050', 'GPU', '', 22000, 'asus_rtx3050.svg'),
    ('MSI RTX 3050', 'GPU', '', 21000, 'msi_rtx3050.svg'),
    ('Gigabyte RTX 3050', 'GPU', '', 21500, 'gigabyte_rtx3050.svg'),
    ('ASUS RTX 3060 12GB', 'GPU', '', 26000, 'asus_rtx3060.svg'),
    ('MSI RTX 3060 12GB', 'GPU', '', 25000, 'msi_rtx3060.svg'),
    ('Gigabyte RTX 3060 12GB', 'GPU', '', 25500, 'gigabyte_rtx3060.svg'),
    ('Zotac RTX 3060 12GB', 'GPU', '', 24000, 'zotac_rtx3060.svg'),
    ('ASUS RTX 3060 Ti', 'GPU', '', 32000, 'asus_rtx3060ti.svg'),
    ('MSI RTX 3060 Ti', 'GPU', '', 31000, 'msi_rtx3060ti.svg'),
    ('Gigabyte RTX 3060 Ti', 'GPU', '', 31500, 'gigabyte_rtx3060ti.svg'),
    ('Zotac RTX 3060 Ti', 'GPU', '', 30000, 'zotac_rtx3060ti.svg'),
    ('ASUS RTX 3070', 'GPU', '', 42000, 'asus_rtx3070.svg'),
    ('MSI RTX 3070', 'GPU', '', 41000, 'msi_rtx3070.svg'),
    ('Gigabyte RTX 3070', 'GPU', '', 41500, 'gigabyte_rtx3070.svg'),
    ('ASUS RTX 3070 Ti', 'GPU', '', 48000, 'asus_rtx3070ti.svg'),
    ('MSI RTX 3070 Ti', 'GPU', '', 47000, 'msi_rtx3070ti.svg'),
    ('ASUS RTX 3080 10GB', 'GPU', '', 62000, 'asus_rtx3080.svg'),
    ('MSI RTX 3080 10GB', 'GPU', '', 60000, 'msi_rtx3080.svg'),
    ('Gigabyte RTX 3080 10GB', 'GPU', '', 61000, 'gigabyte_rtx3080.svg'),
    ('ASUS RTX 3080 Ti', 'GPU', '', 75000, 'asus_rtx3080ti.svg'),
    ('ASUS RTX 3090', 'GPU', '', 95000, 'asus_rtx3090.svg'),
    ('MSI RTX 3090', 'GPU', '', 92000, 'msi_rtx3090.svg'),
    ('Founders RTX 3090 Ti', 'GPU', '', 110000, 'founders_rtx3090ti.svg'),

    # Nvidia 40 Series
    ('ASUS RTX 4060', 'GPU', '', 28000, 'asus_rtx4060.svg'),
    ('MSI RTX 4060', 'GPU', '', 27000, 'msi_rtx4060.svg'),
    ('Gigabyte RTX 4060', 'GPU', '', 27500, 'gigabyte_rtx4060.svg'),
    ('Zotac RTX 4060', 'GPU', '', 26000, 'zotac_rtx4060.svg'),
    ('ASUS RTX 4060 Ti 8GB', 'GPU', '', 36000, 'asus_rtx4060ti_8.svg'),
    ('MSI RTX 4060 Ti 8GB', 'GPU', '', 35000, 'msi_rtx4060ti_8.svg'),
    ('Gigabyte RTX 4060 Ti 8GB', 'GPU', '', 35500, 'gigabyte_rtx4060ti_8.svg'),
    ('Zotac RTX 4060 Ti 16GB', 'GPU', '', 42000, 'zotac_rtx4060ti_16.svg'),
    ('ASUS RTX 4070', 'GPU', '', 55000, 'asus_rtx4070.svg'),
    ('MSI RTX 4070', 'GPU', '', 53000, 'msi_rtx4070.svg'),
    ('Gigabyte RTX 4070', 'GPU', '', 54000, 'gigabyte_rtx4070.svg'),
    ('ASUS RTX 4070 Super', 'GPU', '', 58000, 'asus_rtx4070s.svg'),
    ('MSI RTX 4070 Super', 'GPU', '', 56000, 'msi_rtx4070s.svg'),
    ('ASUS RTX 4070 Ti', 'GPU', '', 72000, 'asus_rtx4070ti.svg'),
    ('MSI RTX 4070 Ti', 'GPU', '', 70000, 'msi_rtx4070ti.svg'),
    ('Gigabyte RTX 4070 Ti', 'GPU', '', 71000, 'gigabyte_rtx4070ti.svg'),
    ('ASUS RTX 4070 Ti Super', 'GPU', '', 78000, 'asus_rtx4070tis.svg'),
    ('MSI RTX 4070 Ti Super', 'GPU', '', 76000, 'msi_rtx4070tis.svg'),
    ('ASUS RTX 4080', 'GPU', '', 105000, 'asus_rtx4080.svg'),
    ('MSI RTX 4080', 'GPU', '', 102000, 'msi_rtx4080.svg'),
    ('Gigabyte RTX 4080', 'GPU', '', 103000, 'gigabyte_rtx4080.svg'),
    ('ASUS RTX 4080 Super', 'GPU', '', 110000, 'asus_rtx4080s.svg'),
    ('MSI RTX 4080 Super', 'GPU', '', 108000, 'msi_rtx4080s.svg'),
    ('ASUS RTX 4090', 'GPU', '', 160000, 'asus_rtx4090.svg'),
    ('MSI RTX 4090', 'GPU', '', 155000, 'msi_rtx4090.svg'),
    ('Gigabyte RTX 4090', 'GPU', '', 158000, 'gigabyte_rtx4090.svg'),
    ('Zotac RTX 4090', 'GPU', '', 150000, 'zotac_rtx4090.svg'),

    # AMD Radeon Series
    ('Sapphire RX 6400', 'GPU', '', 12000, 'sapphire_rx6400.svg'),
    ('MSI RX 6500 XT', 'GPU', '', 15000, 'msi_rx6500xt.svg'),
    ('ASUS RX 6600', 'GPU', '', 21000, 'asus_rx6600.svg'),
    ('Sapphire RX 6600', 'GPU', '', 20000, 'sapphire_rx6600.svg'),
    ('Gigabyte RX 6600', 'GPU', '', 20500, 'gigabyte_rx6600.svg'),
    ('ASUS RX 6600 XT', 'GPU', '', 26000, 'asus_rx6600xt.svg'),
    ('MSI RX 6600 XT', 'GPU', '', 25000, 'msi_rx6600xt.svg'),
    ('Sapphire RX 6700 XT', 'GPU', '', 32000, 'sapphire_rx6700xt.svg'),
    ('ASUS RX 6700 XT', 'GPU', '', 34000, 'asus_rx6700xt.svg'),
    ('Gigabyte RX 6700 XT', 'GPU', '', 33000, 'gigabyte_rx6700xt.svg'),
    ('MSI RX 6750 XT', 'GPU', '', 35000, 'msi_rx6750xt.svg'),
    ('Sapphire RX 6800', 'GPU', '', 45000, 'sapphire_rx6800.svg'),
    ('ASUS RX 6800 XT', 'GPU', '', 52000, 'asus_rx6800xt.svg'),
    ('Sapphire RX 6800 XT', 'GPU', '', 50000, 'sapphire_rx6800xt.svg'),
    ('PowerColor RX 6900 XT', 'GPU', '', 65000, 'powercolor_rx6900xt.svg'),
    ('Sapphire RX 6950 XT', 'GPU', '', 72000, 'sapphire_rx6950xt.svg'),
    ('Sapphire RX 7600', 'GPU', '', 26000, 'sapphire_rx7600.svg'),
    ('ASUS RX 7600', 'GPU', '', 27000, 'asus_rx7600.svg'),
    ('Sapphire RX 7600 XT', 'GPU', '', 32000, 'sapphire_rx7600xt.svg'),
    ('Gigabyte RX 7600 XT', 'GPU', '', 33000, 'gigabyte_rx7600xt.svg'),
    ('Sapphire RX 7700 XT', 'GPU', '', 42000, 'sapphire_rx7700xt.svg'),
    ('ASUS RX 7700 XT', 'GPU', '', 44000, 'asus_rx7700xt.svg'),
    ('Sapphire RX 7800 XT', 'GPU', '', 50000, 'sapphire_rx7800xt.svg'),
    ('Gigabyte RX 7800 XT', 'GPU', '', 52000, 'gigabyte_rx7800xt.svg'),
    ('Sapphire RX 7900 GRE', 'GPU', '', 55000, 'sapphire_rx7900gre.svg'),
    ('ASUS RX 7900 GRE', 'GPU', '', 57000, 'asus_rx7900gre.svg'),
    ('Sapphire RX 7900 XT', 'GPU', '', 75000, 'sapphire_rx7900xt.svg'),
    ('ASUS RX 7900 XT', 'GPU', '', 78000, 'asus_rx7900xt.svg'),
    ('Sapphire RX 7900 XTX', 'GPU', '', 95000, 'sapphire_rx7900xtx.svg'),
    ('ASUS RX 7900 XTX', 'GPU', '', 98000, 'asus_rx7900xtx.svg'),

    # Intel Arc
    ('ASRock Arc A380', 'GPU', '', 11000, 'asrock_a380.svg'),
    ('Sparkle Arc A580', 'GPU', '', 18000, 'sparkle_a580.svg'),
    ('Intel Arc A750', 'GPU', '', 21000, 'intel_a750.svg'),
    ('Intel Arc A770', 'GPU', '', 26000, 'intel_a770.svg'),

    # --- RAM ---
    # DDR4
    ('Corsair Vengeance LPX 8GB 3200', 'RAM', '', 1800, 'corsair_lpx_8_3200.svg'),
    ('Corsair Vengeance LPX 16GB 3200', 'RAM', '', 3500, 'corsair_lpx_16_3200.svg'),
    ('Corsair Vengeance LPX 32GB 3200', 'RAM', '', 6500, 'corsair_lpx_32_3200.svg'),
    ('Corsair Vengeance LPX 64GB 3200', 'RAM', '', 13000, 'corsair_lpx_64_3200.svg'),
    ('Corsair Vengeance LPX 8GB 3600', 'RAM', '', 2000, 'corsair_lpx_8_3600.svg'),
    ('Corsair Vengeance LPX 16GB 3600', 'RAM', '', 3800, 'corsair_lpx_16_3600.svg'),
    ('Corsair Vengeance LPX 32GB 3600', 'RAM', '', 7000, 'corsair_lpx_32_3600.svg'),
    ('Corsair Vengeance LPX 64GB 3600', 'RAM', '', 14000, 'corsair_lpx_64_3600.svg'),
    ('Corsair Vengeance RGB 16GB 3200', 'RAM', '', 4500, 'corsair_rgb_16_3200.svg'),
    ('Corsair Vengeance RGB 32GB 3200', 'RAM', '', 8500, 'corsair_rgb_32_3200.svg'),
    ('Corsair Vengeance RGB 64GB 3200', 'RAM', '', 16000, 'corsair_rgb_64_3200.svg'),
    ('Corsair Vengeance RGB 16GB 3600', 'RAM', '', 5000, 'corsair_rgb_16_3600.svg'),
    ('Corsair Vengeance RGB 32GB 3600', 'RAM', '', 9000, 'corsair_rgb_32_3600.svg'),
    ('Corsair Vengeance RGB 64GB 3600', 'RAM', '', 17000, 'corsair_rgb_64_3600.svg'),
    ('G.Skill Ripjaws V 8GB 3200', 'RAM', '', 1700, 'gskill_ripjaws_8_3200.svg'),
    ('G.Skill Ripjaws V 16GB 3200', 'RAM', '', 3300, 'gskill_ripjaws_16_3200.svg'),
    ('G.Skill Ripjaws V 32GB 3200', 'RAM', '', 6200, 'gskill_ripjaws_32_3200.svg'),
    ('G.Skill Ripjaws V 64GB 3200', 'RAM', '', 12500, 'gskill_ripjaws_64_3200.svg'),
    ('G.Skill Ripjaws V 8GB 3600', 'RAM', '', 1900, 'gskill_ripjaws_8_3600.svg'),
    ('G.Skill Ripjaws V 16GB 3600', 'RAM', '', 3600, 'gskill_ripjaws_16_3600.svg'),
    ('G.Skill Ripjaws V 32GB 3600', 'RAM', '', 6800, 'gskill_ripjaws_32_3600.svg'),
    ('G.Skill Ripjaws V 64GB 3600', 'RAM', '', 13500, 'gskill_ripjaws_64_3600.svg'),
    ('G.Skill Trident Z RGB 16GB 3200', 'RAM', '', 4800, 'gskill_trident_16_3200.svg'),
    ('G.Skill Trident Z RGB 32GB 3200', 'RAM', '', 8800, 'gskill_trident_32_3200.svg'),
    ('G.Skill Trident Z RGB 64GB 3200', 'RAM', '', 16500, 'gskill_trident_64_3200.svg'),
    ('G.Skill Trident Z RGB 16GB 3600', 'RAM', '', 5200, 'gskill_trident_16_3600.svg'),
    ('G.Skill Trident Z RGB 32GB 3600', 'RAM', '', 9500, 'gskill_trident_32_3600.svg'),
    ('G.Skill Trident Z RGB 64GB 3600', 'RAM', '', 17500, 'gskill_trident_64_3600.svg'),
    ('Kingston FURY Beast 8GB 3200', 'RAM', '', 1800, 'kingston_beast_8_3200.svg'),
    ('Kingston FURY Beast 16GB 3200', 'RAM', '', 3400, 'kingston_beast_16_3200.svg'),
    ('Kingston FURY Beast 32GB 3200', 'RAM', '', 6400, 'kingston_beast_32_3200.svg'),
    ('Kingston FURY Beast 8GB 3600', 'RAM', '', 2000, 'kingston_beast_8_3600.svg'),
    ('Kingston FURY Beast 16GB 3600', 'RAM', '', 3700, 'kingston_beast_16_3600.svg'),
    ('Kingston FURY Beast 32GB 3600', 'RAM', '', 6900, 'kingston_beast_32_3600.svg'),
    ('Crucial Ballistix 8GB 3200', 'RAM', '', 1800, 'crucial_bal_8_3200.svg'),
    ('Crucial Ballistix 16GB 3200', 'RAM', '', 3500, 'crucial_bal_16_3200.svg'),
    ('Crucial Ballistix 32GB 3200', 'RAM', '', 6500, 'crucial_bal_32_3200.svg'),
    ('Crucial Ballistix 8GB 3600', 'RAM', '', 2000, 'crucial_bal_8_3600.svg'),
    ('Crucial Ballistix 16GB 3600', 'RAM', '', 3800, 'crucial_bal_16_3600.svg'),
    ('Crucial Ballistix 32GB 3600', 'RAM', '', 7000, 'crucial_bal_32_3600.svg'),
    ('TeamGroup Delta RGB 16GB 3200', 'RAM', '', 4200, 'teamgroup_delta_16_3200.svg'),
    ('TeamGroup Delta RGB 32GB 3200', 'RAM', '', 8000, 'teamgroup_delta_32_3200.svg'),
    ('TeamGroup Delta RGB 16GB 3600', 'RAM', '', 4600, 'teamgroup_delta_16_3600.svg'),
    ('TeamGroup Delta RGB 32GB 3600', 'RAM', '', 8500, 'teamgroup_delta_32_3600.svg'),

    # DDR5
    ('Corsair Vengeance 32GB 5200', 'RAM', '', 9000, 'corsair_veng_32_5200.svg'),
    ('Corsair Vengeance 64GB 5200', 'RAM', '', 17000, 'corsair_veng_64_5200.svg'),
    ('Corsair Vengeance 32GB 5600', 'RAM', '', 9500, 'corsair_veng_32_5600.svg'),
    ('Corsair Vengeance 64GB 5600', 'RAM', '', 18000, 'corsair_veng_64_5600.svg'),
    ('Corsair Vengeance 32GB 6000', 'RAM', '', 10500, 'corsair_veng_32_6000.svg'),
    ('Corsair Vengeance 64GB 6000', 'RAM', '', 20000, 'corsair_veng_64_6000.svg'),
    ('Corsair Vengeance RGB 32GB 6000', 'RAM', '', 11500, 'corsair_rgb_32_6000.svg'),
    ('Corsair Vengeance RGB 64GB 6000', 'RAM', '', 22000, 'corsair_rgb_64_6000.svg'),
    ('Corsair Dominator 32GB 6200', 'RAM', '', 14000, 'corsair_dom_32_6200.svg'),
    ('Corsair Dominator 64GB 6200', 'RAM', '', 27000, 'corsair_dom_64_6200.svg'),
    ('G.Skill Flare X5 32GB 5600', 'RAM', '', 9500, 'gskill_flare_32_5600.svg'),
    ('G.Skill Flare X5 64GB 5600', 'RAM', '', 18000, 'gskill_flare_64_5600.svg'),
    ('G.Skill Flare X5 32GB 6000', 'RAM', '', 10500, 'gskill_flare_32_6000.svg'),
    ('G.Skill Flare X5 64GB 6000', 'RAM', '', 20000, 'gskill_flare_64_6000.svg'),
    ('G.Skill Trident Z5 32GB 6000', 'RAM', '', 12000, 'gskill_z5_32_6000.svg'),
    ('G.Skill Trident Z5 64GB 6000', 'RAM', '', 23000, 'gskill_z5_64_6000.svg'),
    ('G.Skill Trident Z5 32GB 6400', 'RAM', '', 13500, 'gskill_z5_32_6400.svg'),
    ('G.Skill Trident Z5 64GB 6400', 'RAM', '', 26000, 'gskill_z5_64_6400.svg'),
    ('G.Skill Trident Z5 32GB 7200', 'RAM', '', 16000, 'gskill_z5_32_7200.svg'),
    ('G.Skill Trident Z5 64GB 7200', 'RAM', '', 31000, 'gskill_z5_64_7200.svg'),
    ('Kingston FURY Beast 32GB 5200', 'RAM', '', 8800, 'kingston_ddr5_32_5200.svg'),
    ('Kingston FURY Beast 64GB 5200', 'RAM', '', 16500, 'kingston_ddr5_64_5200.svg'),
    ('Kingston FURY Beast 32GB 6000', 'RAM', '', 10000, 'kingston_ddr5_32_6000.svg'),
    ('Kingston FURY Beast 64GB 6000', 'RAM', '', 19000, 'kingston_ddr5_64_6000.svg'),
    ('Crucial 32GB 4800', 'RAM', '', 8000, 'crucial_ddr5_32_4800.svg'),
    ('Crucial 64GB 4800', 'RAM', '', 15500, 'crucial_ddr5_64_4800.svg'),
    ('Crucial Pro 32GB 5600', 'RAM', '', 9200, 'crucial_pro_32_5600.svg'),
    ('Crucial Pro 64GB 5600', 'RAM', '', 17500, 'crucial_pro_64_5600.svg'),
    ('TeamGroup Delta 32GB 6000', 'RAM', '', 11000, 'teamgroup_ddr5_32_6000.svg'),
    ('TeamGroup Delta 64GB 6000', 'RAM', '', 21000, 'teamgroup_ddr5_64_6000.svg'),
    ('TeamGroup Delta 32GB 6400', 'RAM', '', 12500, 'teamgroup_ddr5_32_6400.svg'),
    ('TeamGroup Delta 64GB 6400', 'RAM', '', 24000, 'teamgroup_ddr5_64_6400.svg'),
    ('Adata XPG Lancer 32GB 6000', 'RAM', '', 10500, 'adata_lancer_32_6000.svg'),
    ('Adata XPG Lancer 64GB 6000', 'RAM', '', 20000, 'adata_lancer_64_6000.svg'),

    # --- STORAGE ---
    # HDD
    ('WD Blue 1TB HDD', 'Storage', '', 3500, 'wd_blue_1tb.svg'),
    ('WD Blue 2TB HDD', 'Storage', '', 5000, 'wd_blue_2tb.svg'),
    ('WD Blue 4TB HDD', 'Storage', '', 8500, 'wd_blue_4tb.svg'),
    ('WD Black 1TB HDD', 'Storage', '', 6000, 'wd_black_1tb.svg'),
    ('WD Black 2TB HDD', 'Storage', '', 10000, 'wd_black_2tb.svg'),
    ('WD Black 4TB HDD', 'Storage', '', 16000, 'wd_black_4tb.svg'),
    ('Seagate Barracuda 1TB', 'Storage', '', 3400, 'seagate_bar_1tb.svg'),
    ('Seagate Barracuda 2TB', 'Storage', '', 4800, 'seagate_bar_2tb.svg'),
    ('Seagate Barracuda 4TB', 'Storage', '', 8200, 'seagate_bar_4tb.svg'),
    ('Seagate IronWolf 2TB', 'Storage', '', 6500, 'seagate_iw_2tb.svg'),
    ('Seagate IronWolf 4TB', 'Storage', '', 10500, 'seagate_iw_4tb.svg'),
    ('Toshiba P300 1TB', 'Storage', '', 3300, 'toshiba_p300_1tb.svg'),
    ('Toshiba P300 2TB', 'Storage', '', 4600, 'toshiba_p300_2tb.svg'),

    # SATA SSD
    ('Samsung 870 EVO 250GB', 'Storage', '', 3500, 'samsung_870_250gb.svg'),
    ('Samsung 870 EVO 500GB', 'Storage', '', 4800, 'samsung_870_500gb.svg'),
    ('Samsung 870 EVO 1TB', 'Storage', '', 8000, 'samsung_870_1tb.svg'),
    ('Samsung 870 EVO 2TB', 'Storage', '', 15000, 'samsung_870_2tb.svg'),
    ('Samsung 870 QVO 1TB', 'Storage', '', 7000, 'samsung_870q_1tb.svg'),
    ('Samsung 870 QVO 2TB', 'Storage', '', 13000, 'samsung_870q_2tb.svg'),
    ('Crucial MX500 250GB', 'Storage', '', 3000, 'crucial_mx500_250gb.svg'),
    ('Crucial MX500 500GB', 'Storage', '', 4200, 'crucial_mx500_500gb.svg'),
    ('Crucial MX500 1TB', 'Storage', '', 7500, 'crucial_mx500_1tb.svg'),
    ('Crucial MX500 2TB', 'Storage', '', 14000, 'crucial_mx500_2tb.svg'),
    ('Crucial BX500 240GB', 'Storage', '', 2200, 'crucial_bx500_240gb.svg'),
    ('Crucial BX500 480GB', 'Storage', '', 3500, 'crucial_bx500_480gb.svg'),
    ('Crucial BX500 1TB', 'Storage', '', 6500, 'crucial_bx500_1tb.svg'),
    ('Kingston A400 240GB', 'Storage', '', 2100, 'kingston_a400_240gb.svg'),
    ('Kingston A400 480GB', 'Storage', '', 3400, 'kingston_a400_480gb.svg'),
    ('Kingston A400 960GB', 'Storage', '', 6000, 'kingston_a400_960gb.svg'),
    ('WD Blue SA510 500GB', 'Storage', '', 4000, 'wd_sa510_500gb.svg'),
    ('WD Blue SA510 1TB', 'Storage', '', 7200, 'wd_sa510_1tb.svg'),

    # NVMe Gen3
    ('Samsung 970 EVO Plus 250GB', 'Storage', '', 4000, 'samsung_970_250gb.svg'),
    ('Samsung 970 EVO Plus 500GB', 'Storage', '', 5500, 'samsung_970_500gb.svg'),
    ('Samsung 970 EVO Plus 1TB', 'Storage', '', 9000, 'samsung_970_1tb.svg'),
    ('Samsung 970 EVO Plus 2TB', 'Storage', '', 17000, 'samsung_970_2tb.svg'),
    ('Crucial P3 500GB', 'Storage', '', 3800, 'crucial_p3_500gb.svg'),
    ('Crucial P3 1TB', 'Storage', '', 6800, 'crucial_p3_1tb.svg'),
    ('Crucial P3 2TB', 'Storage', '', 12500, 'crucial_p3_2tb.svg'),
    ('Crucial P3 4TB', 'Storage', '', 26000, 'crucial_p3_4tb.svg'),
    ('WD Blue SN570 250GB', 'Storage', '', 3000, 'wd_sn570_250gb.svg'),
    ('WD Blue SN570 500GB', 'Storage', '', 4000, 'wd_sn570_500gb.svg'),
    ('WD Blue SN570 1TB', 'Storage', '', 7000, 'wd_sn570_1tb.svg'),
    ('WD Blue SN570 2TB', 'Storage', '', 13000, 'wd_sn570_2tb.svg'),
    ('Kingston NV2 250GB', 'Storage', '', 2800, 'kingston_nv2_250gb.svg'),
    ('Kingston NV2 500GB', 'Storage', '', 3600, 'kingston_nv2_500gb.svg'),
    ('Kingston NV2 1TB', 'Storage', '', 6500, 'kingston_nv2_1tb.svg'),
    ('Kingston NV2 2TB', 'Storage', '', 12000, 'kingston_nv2_2tb.svg'),

    # NVMe Gen4 & Gen5
    ('Samsung 980 Pro 500GB', 'Storage', '', 6500, 'samsung_980p_500gb.svg'),
    ('Samsung 980 Pro 1TB', 'Storage', '', 10500, 'samsung_980p_1tb.svg'),
    ('Samsung 980 Pro 2TB', 'Storage', '', 19000, 'samsung_980p_2tb.svg'),
    ('Samsung 990 Pro 1TB', 'Storage', '', 13000, 'samsung_990p_1tb.svg'),
    ('Samsung 990 Pro 2TB', 'Storage', '', 22000, 'samsung_990p_2tb.svg'),
    ('Samsung 990 Pro 4TB', 'Storage', '', 45000, 'samsung_990p_4tb.svg'),
    ('WD Black SN850X 1TB', 'Storage', '', 11000, 'wd_sn850x_1tb.svg'),
    ('WD Black SN850X 2TB', 'Storage', '', 20000, 'wd_sn850x_2tb.svg'),
    ('WD Black SN850X 4TB', 'Storage', '', 42000, 'wd_sn850x_4tb.svg'),
    ('Crucial P5 Plus 500GB', 'Storage', '', 5000, 'crucial_p5p_500gb.svg'),
    ('Crucial P5 Plus 1TB', 'Storage', '', 8500, 'crucial_p5p_1tb.svg'),
    ('Crucial P5 Plus 2TB', 'Storage', '', 16000, 'crucial_p5p_2tb.svg'),
    ('Crucial P3 Plus 500GB', 'Storage', '', 4200, 'crucial_p3p_500gb.svg'),
    ('Crucial P3 Plus 1TB', 'Storage', '', 7200, 'crucial_p3p_1tb.svg'),
    ('Crucial P3 Plus 2TB', 'Storage', '', 13500, 'crucial_p3p_2tb.svg'),
    ('Corsair MP600 Pro 1TB', 'Storage', '', 11500, 'corsair_mp600_1tb.svg'),
    ('Corsair MP600 Pro 2TB', 'Storage', '', 21000, 'corsair_mp600_2tb.svg'),
    ('Kingston KC3000 500GB', 'Storage', '', 6000, 'kingston_kc3000_500gb.svg'),
    ('Kingston KC3000 1TB', 'Storage', '', 9500, 'kingston_kc3000_1tb.svg'),
    ('Kingston KC3000 2TB', 'Storage', '', 18000, 'kingston_kc3000_2tb.svg'),
    ('Adata S70 Blade 1TB', 'Storage', '', 8000, 'adata_s70_1tb.svg'),
    ('Adata S70 Blade 2TB', 'Storage', '', 15500, 'adata_s70_2tb.svg'),
    ('Sabrent Rocket 4 Plus 1TB', 'Storage', '', 12000, 'sabrent_r4_1tb.svg'),
    ('Sabrent Rocket 4 Plus 2TB', 'Storage', '', 23000, 'sabrent_r4_2tb.svg'),
    ('Samsung 990 EVO 1TB', 'Storage', '', 9500, 'samsung_990e_1tb.svg'),
    ('Samsung 990 EVO 2TB', 'Storage', '', 17000, 'samsung_990e_2tb.svg'),
    ('WD Black SN770 1TB', 'Storage', '', 7500, 'wd_sn770_1tb.svg'),
    ('WD Black SN770 2TB', 'Storage', '', 14000, 'wd_sn770_2tb.svg'),
    ('Crucial T700 1TB Gen5', 'Storage', '', 18000, 'crucial_t700_1tb.svg'),
    ('Crucial T700 2TB Gen5', 'Storage', '', 32000, 'crucial_t700_2tb.svg'),
    ('Corsair MP700 1TB Gen5', 'Storage', '', 19000, 'corsair_mp700_1tb.svg'),
    ('Corsair MP700 2TB Gen5', 'Storage', '', 34000, 'corsair_mp700_2tb.svg'),
    ('Gigabyte AORUS Gen5 1TB', 'Storage', '', 19500, 'aorus_gen5_1tb.svg'),
    ('Gigabyte AORUS Gen5 2TB', 'Storage', '', 35000, 'aorus_gen5_2tb.svg'),

    # --- PSUs ---
    # Corsair
    ('Corsair CV450 450W', 'PSU', '', 3500, 'corsair_cv450.svg'),
    ('Corsair CV550 550W', 'PSU', '', 4000, 'corsair_cv550.svg'),
    ('Corsair CV650 650W', 'PSU', '', 5000, 'corsair_cv650.svg'),
    ('Corsair CX550 550W', 'PSU', '', 4800, 'corsair_cx550.svg'),
    ('Corsair CX650 650W', 'PSU', '', 5800, 'corsair_cx650.svg'),
    ('Corsair CX750 750W', 'PSU', '', 6800, 'corsair_cx750.svg'),
    ('Corsair RM650 650W', 'PSU', '', 8500, 'corsair_rm650.svg'),
    ('Corsair RM750 750W', 'PSU', '', 9500, 'corsair_rm750.svg'),
    ('Corsair RM850 850W', 'PSU', '', 11000, 'corsair_rm850.svg'),
    ('Corsair RM1000e 1000W', 'PSU', '', 15000, 'corsair_rm1000e.svg'),
    ('Corsair RM750x 750W', 'PSU', '', 10500, 'corsair_rm750x.svg'),
    ('Corsair RM850x 850W', 'PSU', '', 12500, 'corsair_rm850x.svg'),
    ('Corsair RM1000x 1000W', 'PSU', '', 17000, 'corsair_rm1000x.svg'),
    ('Corsair HX850 850W', 'PSU', '', 15000, 'corsair_hx850.svg'),
    ('Corsair HX1000 1000W', 'PSU', '', 19000, 'corsair_hx1000.svg'),
    ('Corsair HX1200 1200W', 'PSU', '', 24000, 'corsair_hx1200.svg'),
    ('Corsair AX1600i 1600W', 'PSU', '', 45000, 'corsair_ax1600i.svg'),

    # Seasonic
    ('Seasonic SIII 500W', 'PSU', '', 4200, 'seasonic_s3_500.svg'),
    ('Seasonic SIII 650W', 'PSU', '', 5500, 'seasonic_s3_650.svg'),
    ('Seasonic Core GC 500W', 'PSU', '', 5000, 'seasonic_core_500.svg'),
    ('Seasonic Core GC 650W', 'PSU', '', 6500, 'seasonic_core_650.svg'),
    ('Seasonic Focus GX 650W', 'PSU', '', 8800, 'seasonic_gx_650.svg'),
    ('Seasonic Focus GX 750W', 'PSU', '', 10000, 'seasonic_gx_750.svg'),
    ('Seasonic Focus GX 850W', 'PSU', '', 12000, 'seasonic_gx_850.svg'),
    ('Seasonic Focus GX 1000W', 'PSU', '', 16000, 'seasonic_gx_1000.svg'),
    ('Seasonic Prime TX 850W', 'PSU', '', 21000, 'seasonic_tx_850.svg'),
    ('Seasonic Prime TX 1000W', 'PSU', '', 26000, 'seasonic_tx_1000.svg'),
    ('Seasonic Prime TX 1300W', 'PSU', '', 35000, 'seasonic_tx_1300.svg'),

    # EVGA
    ('EVGA 450 BR', 'PSU', '', 3800, 'evga_450br.svg'),
    ('EVGA 500 W1', 'PSU', '', 4000, 'evga_500w1.svg'),
    ('EVGA 600 W1', 'PSU', '', 4800, 'evga_600w1.svg'),
    ('EVGA 500 BQ', 'PSU', '', 4500, 'evga_500bq.svg'),
    ('EVGA 600 BQ', 'PSU', '', 5200, 'evga_600bq.svg'),
    ('EVGA 700 BQ', 'PSU', '', 6000, 'evga_700bq.svg'),
    ('EVGA 650 GT', 'PSU', '', 8000, 'evga_650gt.svg'),
    ('EVGA 750 GT', 'PSU', '', 9200, 'evga_750gt.svg'),
    ('EVGA 850 GT', 'PSU', '', 11000, 'evga_850gt.svg'),
    ('EVGA 650 G5', 'PSU', '', 8500, 'evga_650g5.svg'),
    ('EVGA 750 G5', 'PSU', '', 9800, 'evga_750g5.svg'),
    ('EVGA 850 G5', 'PSU', '', 11500, 'evga_850g5.svg'),
    ('EVGA 1000 G5', 'PSU', '', 15500, 'evga_1000g5.svg'),
    ('EVGA SuperNOVA 850 P2', 'PSU', '', 14000, 'evga_850p2.svg'),
    ('EVGA SuperNOVA 1000 P2', 'PSU', '', 18000, 'evga_1000p2.svg'),
    ('EVGA SuperNOVA 1600 T2', 'PSU', '', 42000, 'evga_1600t2.svg'),

    # Thermaltake & Cooler Master & Others
    ('Thermaltake Smart 430W', 'PSU', '', 3200, 'tt_smart_430.svg'),
    ('Thermaltake Smart 500W', 'PSU', '', 3800, 'tt_smart_500.svg'),
    ('Thermaltake Smart 600W', 'PSU', '', 4500, 'tt_smart_600.svg'),
    ('Thermaltake Smart 700W', 'PSU', '', 5500, 'tt_smart_700.svg'),
    ('Thermaltake Toughpower 650W', 'PSU', '', 7500, 'tt_gf1_650.svg'),
    ('Thermaltake Toughpower 750W', 'PSU', '', 8800, 'tt_gf1_750.svg'),
    ('Thermaltake Toughpower 850W', 'PSU', '', 10500, 'tt_gf1_850.svg'),
    ('Thermaltake Toughpower GF3 850W', 'PSU', '', 12000, 'tt_gf3_850.svg'),
    ('Thermaltake Toughpower GF3 1000W', 'PSU', '', 16000, 'tt_gf3_1000.svg'),
    ('Thermaltake Toughpower GF3 1200W', 'PSU', '', 21000, 'tt_gf3_1200.svg'),
    ('Cooler Master MWE 450W', 'PSU', '', 3400, 'cm_mwe_450.svg'),
    ('Cooler Master MWE 550W', 'PSU', '', 4100, 'cm_mwe_550.svg'),
    ('Cooler Master MWE 650W Bronze', 'PSU', '', 5200, 'cm_mwe_650b.svg'),
    ('Cooler Master MWE 750W Bronze', 'PSU', '', 6200, 'cm_mwe_750b.svg'),
    ('Cooler Master MWE 650W Gold', 'PSU', '', 7800, 'cm_mwe_650g.svg'),
    ('Cooler Master MWE 750W Gold', 'PSU', '', 9000, 'cm_mwe_750g.svg'),
    ('Cooler Master MWE 850W Gold', 'PSU', '', 10800, 'cm_mwe_850g.svg'),
    ('Cooler Master V750 Gold', 'PSU', '', 10500, 'cm_v750_gold.svg'),
    ('Cooler Master V850 Gold', 'PSU', '', 12500, 'cm_v850_gold.svg'),
    ('Cooler Master V1000 Plat', 'PSU', '', 18000, 'cm_v1000_plat.svg'),
    ('MSI MAG A550BN', 'PSU', '', 4200, 'msi_a550bn.svg'),
    ('MSI MAG A650BN', 'PSU', '', 5200, 'msi_a650bn.svg'),
    ('MSI MPG A750GF', 'PSU', '', 8500, 'msi_a750gf.svg'),
    ('MSI MPG A850GF', 'PSU', '', 10500, 'msi_a850gf.svg'),
    ('MSI MPG A1000G', 'PSU', '', 15000, 'msi_a1000g.svg'),
    ('MSI MEG Ai1300P', 'PSU', '', 28000, 'msi_ai1300p.svg'),
    ('DeepCool PK550D', 'PSU', '', 4000, 'dc_pk550d.svg'),
    ('DeepCool PK650D', 'PSU', '', 5000, 'dc_pk650d.svg'),
    ('DeepCool PK750D', 'PSU', '', 6000, 'dc_pk750d.svg'),
    ('DeepCool PQ750M', 'PSU', '', 8500, 'dc_pq750m.svg'),
    ('DeepCool PQ850M', 'PSU', '', 10000, 'dc_pq850m.svg'),
    ('DeepCool PQ1000M', 'PSU', '', 14000, 'dc_pq1000m.svg'),
    ('Gigabyte P450B', 'PSU', '', 3300, 'gigabyte_p450b.svg'),
    ('Gigabyte P550B', 'PSU', '', 4000, 'gigabyte_p550b.svg'),
    ('Gigabyte P650B', 'PSU', '', 5000, 'gigabyte_p650b.svg'),
    ('Gigabyte UD750GM', 'PSU', '', 8000, 'gigabyte_ud750.svg'),
    ('Gigabyte UD850GM', 'PSU', '', 9500, 'gigabyte_ud850.svg'),
    ('Gigabyte UD1000GM', 'PSU', '', 13500, 'gigabyte_ud1000.svg'),

    # --- CASES ---
    ('NZXT H510 Black', 'Case', '', 6500, 'nzxt_h510_blk.svg'),
    ('NZXT H510 White', 'Case', '', 6500, 'nzxt_h510_wht.svg'),
    ('NZXT H510 Elite Black', 'Case', '', 12000, 'nzxt_h510e_blk.svg'),
    ('NZXT H510 Elite White', 'Case', '', 12000, 'nzxt_h510e_wht.svg'),
    ('NZXT H5 Flow Black', 'Case', '', 8000, 'nzxt_h5_flow_b.svg'),
    ('NZXT H5 Flow White', 'Case', '', 8000, 'nzxt_h5_flow_w.svg'),
    ('NZXT H7 Flow Black', 'Case', '', 11000, 'nzxt_h7_flow_b.svg'),
    ('NZXT H7 Flow White', 'Case', '', 11000, 'nzxt_h7_flow_w.svg'),
    ('NZXT H7 Elite Black', 'Case', '', 16000, 'nzxt_h7_elite_b.svg'),
    ('NZXT H7 Elite White', 'Case', '', 16000, 'nzxt_h7_elite_w.svg'),
    ('NZXT H9 Flow Black', 'Case', '', 14000, 'nzxt_h9_flow_b.svg'),
    ('NZXT H9 Flow White', 'Case', '', 14000, 'nzxt_h9_flow_w.svg'),
    ('NZXT H9 Elite Black', 'Case', '', 21000, 'nzxt_h9_elite_b.svg'),
    ('NZXT H9 Elite White', 'Case', '', 21000, 'nzxt_h9_elite_w.svg'),
    ('Corsair 4000D Airflow Black', 'Case', '', 7500, 'corsair_4000d_b.svg'),
    ('Corsair 4000D Airflow White', 'Case', '', 7500, 'corsair_4000d_w.svg'),
    ('Corsair 5000D Airflow Black', 'Case', '', 13500, 'corsair_5000d_b.svg'),
    ('Corsair 5000D Airflow White', 'Case', '', 13500, 'corsair_5000d_w.svg'),
    ('Corsair 7000D Airflow Black', 'Case', '', 22000, 'corsair_7000d_b.svg'),
    ('Corsair 7000D Airflow White', 'Case', '', 22000, 'corsair_7000d_w.svg'),
    ('Corsair iCUE 4000X Black', 'Case', '', 11000, 'corsair_4000x_b.svg'),
    ('Corsair iCUE 4000X White', 'Case', '', 11000, 'corsair_4000x_w.svg'),
    ('Corsair iCUE 5000X Black', 'Case', '', 17000, 'corsair_5000x_b.svg'),
    ('Corsair iCUE 5000X White', 'Case', '', 17000, 'corsair_5000x_w.svg'),
    ('Corsair 220T RGB Black', 'Case', '', 8500, 'corsair_220t_b.svg'),
    ('Corsair 220T RGB White', 'Case', '', 8500, 'corsair_220t_w.svg'),
    ('Corsair Crystal 570X Black', 'Case', '', 15000, 'corsair_570x_b.svg'),
    ('Corsair Crystal 570X White', 'Case', '', 15000, 'corsair_570x_w.svg'),
    ('Lian Li O11 Dynamic Black', 'Case', '', 13000, 'lianli_o11_b.svg'),
    ('Lian Li O11 Dynamic White', 'Case', '', 13000, 'lianli_o11_w.svg'),
    ('Lian Li O11D Evo Black', 'Case', '', 15000, 'lianli_o11e_b.svg'),
    ('Lian Li O11D Evo White', 'Case', '', 15000, 'lianli_o11e_w.svg'),
    ('Lian Li O11 Vision Black', 'Case', '', 14000, 'lianli_o11v_b.svg'),
    ('Lian Li O11 Vision White', 'Case', '', 14000, 'lianli_o11v_w.svg'),
    ('Lian Li O11 XL Black', 'Case', '', 19000, 'lianli_o11xl_b.svg'),
    ('Lian Li O11 XL White', 'Case', '', 19000, 'lianli_o11xl_w.svg'),
    ('Lian Li Lancool 215 Black', 'Case', '', 7000, 'lianli_215_b.svg'),
    ('Lian Li Lancool 215 White', 'Case', '', 7000, 'lianli_215_w.svg'),
    ('Lian Li Lancool 216 Black', 'Case', '', 8500, 'lianli_216_b.svg'),
    ('Lian Li Lancool 216 White', 'Case', '', 8500, 'lianli_216_w.svg'),
    ('Lian Li Lancool III Black', 'Case', '', 13000, 'lianli_lc3_b.svg'),
    ('Lian Li Lancool III White', 'Case', '', 13000, 'lianli_lc3_w.svg'),
    ('Cooler Master Q300L', 'Case', '', 3500, 'cm_q300l.svg'),
    ('Cooler Master MB511', 'Case', '', 5500, 'cm_mb511.svg'),
    ('Cooler Master MB520', 'Case', '', 6000, 'cm_mb520.svg'),
    ('Cooler Master TD500 Black', 'Case', '', 8500, 'cm_td500_b.svg'),
    ('Cooler Master TD500 White', 'Case', '', 8500, 'cm_td500_w.svg'),
    ('Cooler Master H500 ARGB', 'Case', '', 9500, 'cm_h500.svg'),
    ('Cooler Master H500P Mesh', 'Case', '', 13000, 'cm_h500p.svg'),
    ('Cooler Master H500M', 'Case', '', 18000, 'cm_h500m.svg'),
    ('Cooler Master NR200 Black', 'Case', '', 7000, 'cm_nr200_b.svg'),
    ('Cooler Master NR200 White', 'Case', '', 7000, 'cm_nr200_w.svg'),
    ('Cooler Master NR200P Black', 'Case', '', 8500, 'cm_nr200p_b.svg'),
    ('Cooler Master NR200P White', 'Case', '', 8500, 'cm_nr200p_w.svg'),
    ('Fractal Meshify C Black', 'Case', '', 8000, 'fractal_meshc_b.svg'),
    ('Fractal Meshify C White', 'Case', '', 8000, 'fractal_meshc_w.svg'),
    ('Fractal Meshify 2 Black', 'Case', '', 14000, 'fractal_mesh2_b.svg'),
    ('Fractal Meshify 2 White', 'Case', '', 14000, 'fractal_mesh2_w.svg'),
    ('Fractal Define R7 Black', 'Case', '', 15000, 'fractal_r7_b.svg'),
    ('Fractal Define R7 White', 'Case', '', 15000, 'fractal_r7_w.svg'),
    ('Fractal North Charcoal', 'Case', '', 13500, 'fractal_north_b.svg'),
    ('Fractal North Chalk', 'Case', '', 13500, 'fractal_north_w.svg'),
    ('Fractal Torrent Black', 'Case', '', 17000, 'fractal_torrent_b.svg'),
    ('Fractal Torrent White', 'Case', '', 17000, 'fractal_torrent_w.svg'),
    ('Fractal Pop Air Black', 'Case', '', 7500, 'fractal_pop_b.svg'),
    ('Fractal Pop Air White', 'Case', '', 7500, 'fractal_pop_w.svg'),
    ('Phanteks P300A Black', 'Case', '', 5500, 'phan_p300a_b.svg'),
    ('Phanteks P400A Black', 'Case', '', 7500, 'phan_p400a_b.svg'),
    ('Phanteks P400A White', 'Case', '', 7500, 'phan_p400a_w.svg'),
    ('Phanteks G360A Black', 'Case', '', 8500, 'phan_g360a_b.svg'),
    ('Phanteks G360A White', 'Case', '', 8500, 'phan_g360a_w.svg'),
    ('Phanteks NV5 Black', 'Case', '', 9500, 'phan_nv5_b.svg'),
    ('Phanteks NV5 White', 'Case', '', 9500, 'phan_nv5_w.svg'),
    ('Phanteks NV7 Black', 'Case', '', 18000, 'phan_nv7_b.svg'),
    ('Phanteks NV7 White', 'Case', '', 18000, 'phan_nv7_w.svg'),
    ('Phanteks Evolv X Black', 'Case', '', 19000, 'phan_evolvx_b.svg'),
    ('Montech Air 903 Black', 'Case', '', 6500, 'montech_903_b.svg'),
    ('Montech Air 903 White', 'Case', '', 6500, 'montech_903_w.svg'),
    ('Montech Sky Two Black', 'Case', '', 9000, 'montech_sky_b.svg'),
    ('Montech Sky Two White', 'Case', '', 9000, 'montech_sky_w.svg'),
    ('DeepCool CH560 Black', 'Case', '', 8500, 'dc_ch560_b.svg'),
    ('DeepCool CH560 White', 'Case', '', 8500, 'dc_ch560_w.svg'),
    ('DeepCool CC560 Black', 'Case', '', 4500, 'dc_cc560_b.svg'),
    ('DeepCool CC560 White', 'Case', '', 4500, 'dc_cc560_w.svg'),
    ('DeepCool Macube 110 Black', 'Case', '', 4000, 'dc_macube_b.svg'),
    ('DeepCool Macube 110 White', 'Case', '', 4000, 'dc_macube_w.svg'),
]
        
        insert_query = "INSERT INTO components (name, category, socket, price, image, image_data, image_mime) VALUES (%s, %s, %s, %s, %s, NULL, NULL)"
        cursor.executemany(insert_query, components_data)
        connection.commit()
        inserted_components = len(components_data)
        print(f" Inserted {inserted_components} sample components")
        
        # Insert sample users
        print(" Inserting sample users...")
        users_data = [
            ('john_doe', 'password123'),
            ('jane_smith', 'secure456'),
        ]
        
        insert_users = "INSERT IGNORE INTO users (username, password) VALUES (%s, %s)"
        cursor.executemany(insert_users, users_data)
        connection.commit()
        print(f"Inserted {len(users_data)} sample users")

        uploads_dir = Path(__file__).resolve().parent / "static" / "uploads"
        migrated_count, missing_count = migrate_images_from_uploads(cursor, uploads_dir)
        connection.commit()
        print(f" Migrated {migrated_count} images from static/uploads to database")
        if missing_count:
            print(f" {missing_count} image references were not found in static/uploads")
        
        print("\n" + "="*50)
        print("✓ Database setup completed successfully!")
        print("="*50)
        print("\n Database Info:")
        print("  Database: pc")
        print("  Tables: users, components, cart, saved_builds")
        print(f"  Components: {inserted_components} sample items")
        print(f"  App User: {app_db_user}")
        print(f"  Images in DB this run: {migrated_count}")
        print("  Sample Users:")
        print("    - username: john_doe, password: password123")
        print("    - username: jane_smith, password: secure456")
        print("\n You can now run the Flask app with: python app.py\n")
        
        cursor.close()
        connection.close()
        
    except Error as e:
        print(f" Error: {e}")
        if getattr(e, "errno", None) in (1045, 1698):
            print("\nMySQL authentication failed.")
            print("Tried users: " + ", ".join(attempted_users))
            print("Set admin credentials via environment variables and retry:")
            print("  DB_ADMIN_USER=<mysql_user> DB_ADMIN_PASSWORD=<mysql_password> python3 setup_db.py")
            print("\nIf your system uses root socket authentication, run once:")
            print("  sudo mysql -e \"CREATE DATABASE IF NOT EXISTS pc;\"")
            print("  sudo mysql -e \"CREATE USER IF NOT EXISTS 'pcapp'@'localhost' IDENTIFIED BY 'jaat';\"")
            print("  sudo mysql -e \"GRANT ALL PRIVILEGES ON pc.* TO 'pcapp'@'localhost'; FLUSH PRIVILEGES;\"")
        return False
    
    return True

if __name__ == "__main__":
    print("\n PC Recommendation System - Database Setup\n")
    success = create_database()
    exit(0 if success else 1)
