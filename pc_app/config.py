import os


def get_settings():
    return {
        "APP_SECRET_KEY": os.getenv("APP_SECRET_KEY", "dev-secret-key-change-me"),
        "DB_HOST": os.getenv("DB_HOST", "localhost"),
        "DB_PORT": int(os.getenv("DB_PORT", "3306")),
        "DB_USER": os.getenv("DB_USER", "pcapp"),
        "DB_PASSWORD": os.getenv("DB_PASSWORD", "jaat"),
        "DB_NAME": os.getenv("DB_NAME", "pc"),
        "ADMIN_USERNAME": os.getenv("ADMIN_USERNAME", "admin"),
        "ADMIN_PASSWORD": os.getenv("ADMIN_PASSWORD", "admin123"),
    }
