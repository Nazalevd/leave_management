import sqlite3

connection = sqlite3.connect('veritabani.db')
cursor=connection.cursor()

cursor.execute('''
               CREATE TABLE IF NOT EXISTS users(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               username TEXT NOT NULL,
               password TEXT NOT NULL,
               role TEXT NOT NULL DEFAULT 'employee')
               ''')

cursor.execute('''
               CREATE TABLE IF NOT EXISTS employees( 
               id INTEGER PRIMARY KEY AUTOINCREMENT,
<<<<<<< HEAD
               personnel_number TEXT UNIQUE NOT NULL,
=======
>>>>>>> 1f3887fda3cba44cb2ebbb6ed7c54152ba444a48
               first_name TEXT NOT NULL,
               last_name TEXT NOT NULL,
               remaining_leave_days INTEGER DEFAULT 20,
               user_id INTEGER UNIQUE)
''')

cursor.execute('''
               CREATE TABLE IF NOT EXISTS leave_requests(
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               employee_id INTEGER NOT NULL,
               start_date DATE NOT NULL,
               end_date DATE NOT NULL,
               request_date DATE NOT NULL DEFAULT (date('now')),
               status TEXT NOT NULL DEFAULT 'Beklemede',
               is_seen_by_employee INTEGER NOT NULL DEFAULT 0,
               FOREIGN KEY (employee_id) REFERENCES employees (id))
               ''')
#FOREIGN KEY (employee_id) REFERENCES employees (id) 
# Bu kural, var olmayan bir çalışana ait 
#izin talebi oluşturulmasını engeller.# 
               
print("Veritabanı ve tüm tablolar başarıyla oluşturuldu.")
# Commit işlemi yaparak değişiklikleri kaydediyoruz
connection.commit()
connection.close() 
