from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify #flask kütüphanesi
from datetime import datetime #tarih işlemleri için kütüphane
from werkzeug.security import check_password_hash, generate_password_hash #password hashing için kütüphane 
import sqlite3 #veritabanı işlemleri için kütüphane 


app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key_here' #oturum yönetimi için gizli anahtar


def get_db_connection(): #veritabanı bağlantısı kurma fonksiyonu
    conn = sqlite3.connect('veritabani.db')
    conn.row_factory = sqlite3.Row #conn.row_factory özelliği, SQLite veritabanından döndürülen satırların nasıl temsil edileceğini belirler.
    return conn


@app.route('/', methods=('GET', 'POST'))
def login(): #giriş sayfası
    if 'user_id' in session:
        return redirect(url_for('dashboard')) #zaten giriş yapmışsa dashboard sayfasına yönlendir

    if request.method == 'POST': 
        username = request.form['username'] 
        password = request.form['password'] 
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone() #kullanıcıyı veritabanında arama
        conn.close()

        if user is None:
            flash('Personel Numarası veya şifre hatalı!', 'danger')
        elif not user['password']:
            flash('Sisteme ilk defa giriş yapıyorsunuz. Lütfen yeni bir şifre belirleyin.', 'info') #şifre belirleme sayfasına yönlendirme
            session['user_id_to_set_password'] = user['id']
            return redirect(url_for('set_password'))
        elif not check_password_hash(user['password'], password):
            flash('Personel Numarası veya şifre hatalı!', 'danger')
        else:
            session.clear()
            session['user_id'] = user['id']
            session['role'] = user['role'] 
            flash('Başarıyla giriş yaptınız!', 'success')
            return redirect(url_for('dashboard'))

    return render_template('login.html')

@app.route('/set_password', methods=('GET', 'POST'))
def set_password():
    if 'user_id_to_set_password' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        password = request.form['password']
        password_confirm = request.form['password_confirm']

        if password != password_confirm:
            flash('Girdiğiniz şifreler eşleşmiyor!', 'danger')
        elif not password:
            flash('Şifre alanı boş bırakılamaz.', 'danger')
        else:
            user_id = session['user_id_to_set_password']
            hashed_password = generate_password_hash(password)
            conn = get_db_connection()
            conn.execute('UPDATE users SET password = ? WHERE id = ?', (hashed_password, user_id)) #şifreyi veritabanına kaydetme
            conn.commit()
            conn.close()
            session.pop('user_id_to_set_password', None)
            flash('Şifreniz başarıyla oluşturuldu. Şimdi giriş yapabilirsiniz.', 'success')
            return redirect(url_for('login'))

    return render_template('set_password.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Başarıyla çıkış yaptınız.', 'info')
    return redirect(url_for('login'))


@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session:
        return redirect(url_for('login'))

    if session['role'] == 'admin':
        conn = get_db_connection()

        total_employees = conn.execute('SELECT COUNT(id) FROM employees').fetchone()[0] #toplam çalışan sayısı

        pending_count = conn.execute("SELECT COUNT(id) FROM leave_requests WHERE status = 'Beklemede'").fetchone()[0] #bekleyen izin talepleri sayısı
        
        today_str = datetime.now().strftime('%Y-%m-%d') 
        #bugün izinli olan çalışanlar
        on_leave_today = conn.execute('''
            SELECT e.first_name, e.last_name FROM leave_requests lr 
            JOIN employees e ON lr.employee_id = e.id
            WHERE lr.status = 'Onaylandı' AND ? BETWEEN lr.start_date AND lr.end_date
        ''', (today_str,)).fetchall() 

        conn.close()
        return render_template('dashboard.html', 
                               total_employees=total_employees,
                               pending_count=pending_count,
                               on_leave_today=on_leave_today) 
    
    else:
        conn = get_db_connection()
        employee = conn.execute('SELECT * FROM employees WHERE user_id = ?', (session['user_id'],)).fetchone()
        conn.close()
        if employee:
            return redirect(url_for('employee_detail', id=employee['id']))
        else:
            flash("Hesabınız henüz bir çalışan profili ile ilişkilendirilmemiş. Lütfen yöneticinizle iletişime geçin.", "warning")
            return render_template('dashboard.html')


@app.route('/employees')
def employee_list():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Bu sayfaya erişim yetkiniz yok!', 'danger')
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees').fetchall()
    conn.close()
    return render_template('index.html', employees=employees)

@app.route('/add', methods=('GET', 'POST'))
def add():
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        personnel_number = request.form['personnel_number']

        conn = get_db_connection()
        employee_exists = conn.execute('SELECT id FROM employees WHERE personnel_number = ?', (personnel_number,)).fetchone()
        user_exists = conn.execute('SELECT id FROM users WHERE username = ?', (personnel_number,)).fetchone()

        if employee_exists or user_exists:
            flash(f"Personel Numarası '{personnel_number}' zaten sistemde kayıtlı.", 'danger')
        else:
            user_cursor = conn.execute('INSERT INTO users (username) VALUES (?)', (personnel_number,))
            new_user_id = user_cursor.lastrowid
            
            conn.execute('INSERT INTO employees (first_name, last_name, personnel_number, user_id) VALUES (?, ?, ?, ?)',
                         (first_name, last_name, personnel_number, new_user_id))
            conn.commit()
            flash(f"'{first_name} {last_name}' adlı çalışan başarıyla eklendi. Personele giriş yapması için '{personnel_number}' numarasını verebilirsiniz.", "success")
        conn.close()
        return redirect(url_for('employee_list'))
            
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=('GET', 'POST'))
def edit(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        conn.execute('UPDATE employees SET first_name = ?, last_name = ? WHERE id = ?', (first_name, last_name, id))
        conn.commit()
        conn.close()
        return redirect(url_for('employee_list'))

    employee = conn.execute('SELECT * FROM employees WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('edit.html', employee=employee)

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('dashboard'))
    
    conn = get_db_connection()
    
    employee_to_delete = conn.execute('SELECT user_id FROM employees WHERE id = ?', (id,)).fetchone()
    user_id_to_delete = None
    if employee_to_delete:
        user_id_to_delete = employee_to_delete['user_id']

    conn.execute('DELETE FROM employees WHERE id = ?', (id,))
    
    if user_id_to_delete:
        conn.execute('DELETE FROM users WHERE id = ?', (user_id_to_delete,))
    
    conn.commit()
    conn.close()
    
    flash('Çalışan ve ona bağlı kullanıcı hesabı başarıyla silindi.', 'success')
    return redirect(url_for('employee_list'))

@app.route('/pending_requests')
def pending_requests():
    if 'user_id' not in session or session.get('role') != 'admin':
        flash('Bu sayfaya erişim yetkiniz yok!', 'danger')
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    requests = conn.execute('''
        SELECT lr.id, lr.start_date, lr.end_date, e.first_name, e.last_name
        FROM leave_requests lr JOIN employees e ON lr.employee_id = e.id
        WHERE lr.status = 'Beklemede' ORDER BY lr.request_date
    ''').fetchall()
    conn.close()
    return render_template('pending_requests.html', requests=requests)

@app.route('/handle_request/<int:request_id>', methods=['POST'])
def handle_request(request_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('dashboard'))

    conn = get_db_connection()
    action = request.form['action']

    if action == 'approve':
        leave_req = conn.execute('SELECT * FROM leave_requests WHERE id = ?', (request_id,)).fetchone()
        if leave_req:
            start_date = datetime.strptime(leave_req['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(leave_req['end_date'], '%Y-%m-%d').date()
            requested_days = (end_date - start_date).days 
            conn.execute('UPDATE employees SET remaining_leave_days = remaining_leave_days - ? WHERE id = ?',
                         (requested_days, leave_req['employee_id']))
            conn.execute("UPDATE leave_requests SET status = 'Onaylandı' WHERE id = ?", (request_id,))
            flash('İzin talebi onaylandı.', 'success')
    elif action == 'reject':
        conn.execute("UPDATE leave_requests SET status = 'Reddedildi' WHERE id = ?", (request_id,))
        flash('İzin talebi reddedildi.', 'warning')
    
    conn.commit()
    conn.close()
    return redirect(url_for('pending_requests'))

@app.route('/employee/<int:id>', methods=('GET', 'POST'))
def employee_detail(id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
        
    conn = get_db_connection()
    employee = conn.execute('SELECT * FROM employees WHERE id = ?', (id,)).fetchone()

    if session.get('role') != 'admin' and (employee is None or employee['user_id'] != session['user_id']):
        flash('Bu sayfaya erişim yetkiniz yok!', 'danger')
        conn.close()
        return redirect(url_for('dashboard'))

    if request.method == 'POST':
        start_date_str = request.form['start_date']
        end_date_str = request.form['end_date']
        
        if start_date_str and end_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            today = datetime.now().date()
            
            requested_days = (end_date - start_date).days 

            if end_date < start_date:
                flash('Hata: Bitiş tarihi, başlangıç tarihinden önce olamaz!', 'danger')
            elif start_date < today:
                flash('Hata: Geçmiş bir tarih için izin talebi oluşturulamaz!', 'danger')
            elif start_date == today:
                flash('Hata: Gün başladıktan sonra, bugün için izin talebi oluşturulamaz!', 'danger')
            elif employee['remaining_leave_days'] < requested_days:
                flash(f"Hata: Yetersiz izin günü! İzin talebiniz oluşturulamadı. ", 'danger')
            else:
                overlapping_leaves = conn.execute('''
                    SELECT id FROM leave_requests WHERE employee_id = ? AND status != 'Reddedildi' AND (
                        (start_date <= ? AND end_date >= ?) OR (start_date <= ? AND end_date >= ?) OR
                        (start_date >= ? AND end_date <= ?)
                    )
                ''', (id, start_date_str, start_date_str, end_date_str, end_date_str, start_date_str, end_date_str)).fetchone()

                if overlapping_leaves:
                    flash('Hata: Seçtiğiniz tarih aralığı, mevcut bir izin talebinizle çakışıyor!', 'danger')
                else:
                    conn.execute('INSERT INTO leave_requests (employee_id, start_date, end_date) VALUES (?, ?, ?)',
                                 (id, start_date_str, end_date_str))
                    conn.commit()
                    flash('İzin talebiniz başarıyla yönetici onayına gönderildi!', 'success')
            
            conn.close()
            return redirect(url_for('employee_detail', id=id))

    
    leave_requests = conn.execute('SELECT * FROM leave_requests WHERE employee_id = ? ORDER BY start_date DESC', (id,)).fetchall()
    conn.close()
    
    if employee is None:
        return "Çalışan bulunamadı!", 404
    
    
    return render_template('employee_detail.html', employee=employee, requests=leave_requests)
@app.route('/cancel_request/<int:request_id>', methods=['POST'])
def cancel_request(request_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))

    conn = get_db_connection()
    leave_request = conn.execute('SELECT * FROM leave_requests WHERE id = ?', (request_id,)).fetchone()

    employee = conn.execute('SELECT id FROM employees WHERE user_id = ?', (session['user_id'],)).fetchone()

    if leave_request is None or leave_request['employee_id'] != employee['id']:
        flash("Bu işlemi yapma yetkiniz yok!", "danger")
        conn.close()
        return redirect(url_for('dashboard'))

    if leave_request['status'] == 'Beklemede':
        conn.execute('DELETE FROM leave_requests WHERE id = ?', (request_id,))
        conn.commit()
        flash("İzin talebiniz başarıyla iptal edildi.", "success")
    else:
        flash("Sadece 'Beklemede' durumundaki talepler iptal edilebilir.", "warning")
        
    conn.close()
    return redirect(url_for('employee_detail', id=leave_request['employee_id']))

@app.route('/api/leaves/<int:employee_id>')
def api_leaves(employee_id):
    if 'user_id' not in session:
        return jsonify([])

    conn = get_db_connection()
    leave_requests = conn.execute("SELECT * FROM leave_requests WHERE employee_id = ? AND status = 'Onaylandı'", (employee_id,)).fetchall()
    conn.close()

    events = []
    for req in leave_requests:
        events.append({
            'title': 'İzinli',
            'start': req['start_date'],
            'end': req['end_date'] 
        })

    return jsonify(events)

@app.route('/api/all_leaves')
def api_all_leaves():
    if 'user_id' not in session or session.get('role') != 'admin':
        return jsonify([]) 

    conn = get_db_connection()
    all_leave_requests = conn.execute('''
        SELECT lr.start_date, lr.end_date, e.first_name, e.last_name 
        FROM leave_requests lr
        JOIN employees e ON lr.employee_id = e.id
        WHERE lr.status = 'Onaylandı'
    ''').fetchall()
    conn.close()

    events = []
    for req in all_leave_requests:
        events.append({
            'title': f"{req['first_name']} {req['last_name']}",
            'start': req['start_date'],
            'end': req['end_date'], 
            'allDay': True
        })

    return jsonify(events)

if __name__ == '__main__':
    app.run(debug=True)