import sqlite3

connection = sqlite3.connect('veritabani.db')
cursor = connection.cursor()

sample_employees = [
    ('1001', 'Ahmet', 'Yılmaz', 20),
    ('1002', 'Mehmet', 'Demir', 20),
    ('1003', 'Ayşe', 'Kara', 20),
    ('1004', 'Ceren', 'Aktuğ', 20),
]

for personnel_number, first_name, last_name, leave_days in sample_employees:
    try:

        user_cursor = cursor.execute('INSERT INTO users (username) VALUES (?)', (personnel_number,))
        new_user_id = user_cursor.lastrowid
    
        cursor.execute('INSERT INTO employees (personnel_number, first_name, last_name, remaining_leave_days, user_id) VALUES (?, ?, ?, ?, ?)',
                     (personnel_number, first_name, last_name, leave_days, new_user_id))
    except sqlite3.IntegrityError:
        print(f"'{personnel_number}' numaralı personel veya kullanıcı zaten mevcut. Atlanıyor.")

connection.commit()
print("Örnek veriler ve kullanıcı hesapları başarıyla eklendi.")
connection.close()