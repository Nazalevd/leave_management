import sqlite3

connection = sqlite3.connect('veritabani.db')
cursor = connection.cursor()

sample_employees = [
<<<<<<< HEAD
    ('1001','Ahmet', 'Yılmaz', 20),
    ('1002','Mehmet', 'Demir', 20),
    ('1003','Ayşe', 'Kara', 20),
    ('1004','Ceren', 'Aktuğ', 20),

]
cursor.executemany(
    'INSERT INTO employees (personnel_number, first_name, last_name, remaining_leave_days) VALUES (?, ?, ?, ?)',
=======
    ('Ahmet', 'Yılmaz', 20),
    ('Mehmet', 'Demir', 15),
    ('Ayşe', 'Kara', 18),
]
cursor.executemany(
    'INSERT INTO employees (first_name, last_name, remaining_leave_days) VALUES (?, ?, ?)',
>>>>>>> 1f3887fda3cba44cb2ebbb6ed7c54152ba444a48
      sample_employees)

connection.commit()
print("Örnek veriler başarıyla eklendi.")
connection.close()