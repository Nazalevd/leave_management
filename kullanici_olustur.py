import sqlite3
from werkzeug.security import generate_password_hash

connection = sqlite3.connect('veritabani.db')
cursor = connection.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL DEFAULT 'employee'
    )
''')

username = 'admin'
password = 'password123' 
hashed_password = generate_password_hash(password)


try:
    cursor.execute("INSERT INTO users (username, password, role) VALUES (?, ?, 'admin')",
                   (username, hashed_password))

    print(f"'{username}' kullanıcısı 'admin' rolüyle başarıyla oluşturuldu.")
    print(f"Giriş için kullanacağın bilgiler: Kullanıcı Adı: {username}, Şifre: {password}")

except sqlite3.IntegrityError:
    print(f"Kullanıcı '{username}' zaten mevcut.")


connection.commit()
connection.close()