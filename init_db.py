import mysql.connector
from config import Config

def init_db():
    # make db if db no there
    conn = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD
    )
    cursor = conn.cursor()
    cursor.execute(f"CREATE DATABASE IF NOT EXISTS {Config.DB_NAME}")
    cursor.close()
    conn.close()

    # connect to the db now
    conn = mysql.connector.connect(
        host=Config.DB_HOST,
        user=Config.DB_USER,
        password=Config.DB_PASSWORD,
        database=Config.DB_NAME
    )
    cursor = conn.cursor()

    print("Creating tables...")

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(255) UNIQUE NOT NULL,
        password_hash VARCHAR(255) NOT NULL
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS links (
        id INT AUTO_INCREMENT PRIMARY KEY,
        short_id VARCHAR(255) UNIQUE NOT NULL,
        long_url TEXT NOT NULL,
        owner_username VARCHAR(255) DEFAULT NULL,
        admin_password VARCHAR(255) NOT NULL,
        is_lucky_draw BOOLEAN DEFAULT FALSE,
        link_lock_hash VARCHAR(255) DEFAULT NULL,
        FOREIGN KEY (owner_username) REFERENCES users(username) ON DELETE SET NULL
    )
    ''')

    cursor.execute('''
    CREATE TABLE IF NOT EXISTS clicks (
        id INT AUTO_INCREMENT PRIMARY KEY,
        short_id VARCHAR(255) NOT NULL,
        click_timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (short_id) REFERENCES links(short_id) ON DELETE CASCADE
    )
    ''')

    conn.commit()
    cursor.close()
    conn.close()
    print("database making is success!!!")

if __name__ == "__main__":
    init_db()
