<<<<<<< HEAD
from flask import Flask, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from werkzeug.security import check_password_hash, generate_password_hash
import sqlite3

app = Flask(__name__)   

app.config['SECRET_KEY'] = 'your_secret_key_here'
# Flask uygulaması için gizli bir anahtar belirler.
# Bu anahtar, oturum yönetimi ve form güvenliği gibi işlemler için kullanılır.  

=======
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)   
# Flask uygulamasını başlatır.
>>>>>>> 1f3887fda3cba44cb2ebbb6ed7c54152ba444a48
def get_db_connection():
    conn = sqlite3.connect('veritabani.db')
    conn.row_factory = sqlite3.Row
    return conn
# Bu fonksiyon, veritabanına bağlanmak için kullanılır.
<<<<<<< HEAD


@app.route('/', methods=('GET', 'POST'))
def login():

    if 'user_id' in session:

        return redirect(url_for('dashboard'))
    # Eğer kullanıcı zaten giriş yapmışsa, kontrol paneline yönlendirir.

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        # Kullanıcı adı ve şifreyi veritabanından alır.

        if user is None or not user['password'] or not check_password_hash(user['password'], password):

            flash('Kullanıcı adı veya şifre hatalı!', 'danger')
            # Eğer kullanıcı bulunamazsa veya şifre yanlışsa, hata mesajı gösterir.

        else:
            session.clear()
            session['user_id'] = user['id']
            session['role'] = user['role']

            flash('Başarıyla giriş yaptınız!', 'success')
            return redirect(url_for('dashboard'))
            # Eğer kullanıcı adı ve şifre doğruysa, oturumu başlatır ve kontrol paneline yönlendirir.

    return render_template('login.html')


@app.route('/activate', methods=('GET', 'POST'))
def activate_step1():

    if request.method == 'POST':
        personnel_number = request.form['personnel_number']
        conn = get_db_connection()
        employee = conn.execute('SELECT * FROM employees WHERE personnel_number = ?', (personnel_number,)).fetchone()
        error = None
        # Personel numarasını veritabanından alır.

        if not employee:
            error = 'Bu personel numarası sistemde kayıtlı değil.'
            # Eğer personel numarası bulunamazsa, hata mesajı gösterir.

        elif employee['user_id'] is not None:
            error = 'Bu personel için zaten bir hesap aktive edilmiş. Lütfen giriş yapın.'
            # Eğer personel numarası zaten bir kullanıcıya bağlıysa, hata mesajı gösterir.
        
        if error is None:
            session['employee_id_to_activate'] = employee['id']
            conn.close()
            return redirect(url_for('activate_step2'))
            # Eğer hata yoksa, session'a çalışan ID'sini kaydeder ve ikinci adıma yönlendirir.
        else:
            flash(error, 'danger')
            conn.close()
            #Eğer hata varsa, kullanıcıya gösterir ve veritabanı bağlantısını kapatır.

    return render_template('activate_step1.html')


@app.route('/activate/create', methods=('GET', 'POST'))
def activate_step2():

    if 'employee_id_to_activate' not in session:
        return redirect(url_for('activate_step1'))
    # Eğer session'da çalışan ID'si yoksa, ilk adıma yönlendirir.

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        password_confirm = request.form['password_confirm']
        
        conn = get_db_connection()
        user_exists = conn.execute('SELECT id FROM users WHERE username = ?', (username,)).fetchone()
        
        error = None
        # Kullanıcı adının veritabanında zaten var olup olmadığını kontrol eder.

        if password != password_confirm:
            error = 'Girdiğiniz şifreler eşleşmiyor.'
        # Eğer şifreler eşleşmiyorsa, hata mesajı gösterir.

        elif user_exists:
            error = f"Kullanıcı adı '{username}' zaten alınmış."
        # Eğer kullanıcı adı zaten varsa, hata mesajı gösterir.
        
        if error is None:
            employee_id = session['employee_id_to_activate']
            hashed_password = generate_password_hash(password)
            # Şifreyi hash'ler, güvenli bir şekilde saklar.
            
            user_cursor = conn.execute('INSERT INTO users (username, password) VALUES (?, ?)', (username, hashed_password))
            new_user_id = user_cursor.lastrowid
            # Yeni kullanıcıyı veritabanına ekler ve ID'sini alır.
            conn.execute('UPDATE employees SET user_id = ? WHERE id = ?', (new_user_id, employee_id))
            # Çalışanın user_id'sini günceller.   
            
            conn.commit()
            conn.close()
            
            session.pop('employee_id_to_activate', None) # Geçici session'ı temizle
            flash('Hesabınız başarıyla aktive edildi. Şimdi giriş yapabilirsiniz.', 'success')
            # Başarılı bir şekilde hesap aktive edildiğinde kullanıcıya mesaj gösterir.
            return redirect(url_for('login'))
        
        else:
            flash(error, 'danger')
            conn.close()
            # Eğer hata varsa, kullanıcıya gösterir ve veritabanı bağlantısını kapatır.

    return render_template('activate_step2.html')
    # Bu fonksiyon, kullanıcı hesabını aktive etmek için kullanılır.


@app.route('/logout')
def logout():

    session.clear()
    flash('Başarıyla çıkış yaptınız.', 'info')
    return redirect(url_for('login'))
    # Bu fonksiyon, kullanıcıyı oturumdan çıkartır ve giriş sayfasına yönlendirir.


@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect(url_for('login'))
        # Eğer kullanıcı giriş yapmamışsa, login sayfasına yönlendirir.
    
    if session['role'] == 'admin':
        return render_template('dashboard.html') 
        #Kontrol paneli için admin'e özel bir sayfa gösterir.

    else:
        conn = get_db_connection()
        employee = conn.execute('SELECT * FROM employees WHERE user_id = ?', (session['user_id'],)).fetchone()
        conn.close()
        # Eğer kullanıcı admin değilse, çalışan bilgilerini alır.

        if employee:
            return redirect(url_for('employee_detail', id=employee['id']))
            # Eğer çalışan bilgisi varsa, o çalışanın detay sayfasına yönlendirir.
        else:
            flash("Hesabınız henüz bir çalışan profili ile ilişkilendirilmemiş.", "warning")
            return render_template('dashboard.html')
  


@app.route('/employees')
def employee_list():

    if 'user_id' not in session:
        flash('Bu sayfayı görmek için lütfen giriş yapın.', 'warning')
        return redirect(url_for('login'))
        # Eğer kullanıcı giriş yapmamışsa, login sayfasına yönlendirir.
    
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees').fetchall()
    conn.close()
    return render_template('index.html', employees=employees)
    # Bu fonksiyon, çalışanların listesini gösterir.
=======
# Bağlantı açıldığında, sonuçları sözlük benzeri nesneler olarak döndürür.
>>>>>>> 1f3887fda3cba44cb2ebbb6ed7c54152ba444a48


@app.route('/')
def index():
<<<<<<< HEAD

=======
>>>>>>> 1f3887fda3cba44cb2ebbb6ed7c54152ba444a48
    conn = get_db_connection()
    employees = conn.execute('SELECT * FROM employees').fetchall()
    conn.close()
    return render_template('index.html', employees=employees)
<<<<<<< HEAD
    # Bu fonksiyon, ana sayfada çalışanların listesini gösterir.


@app.route('/pending_requests')
def pending_requests():

    if 'user_id' not in session:
            flash('Bu sayfayı görmek için lütfen giriş yapın.', 'warning')
            return redirect(url_for('login'))
            # Eğer kullanıcı giriş yapmamışsa, login sayfasına yönlendirir.

    conn = get_db_connection()
    # Veritabanına bağlanır ve bekleyen izin taleplerini alır.
    requests = conn.execute('''
        SELECT lr.id, lr.start_date, lr.end_date, e.first_name, e.last_name
        FROM leave_requests lr JOIN employees e ON lr.employee_id = e.id
        WHERE lr.status = 'Beklemede'
        ORDER BY lr.request_date
    ''').fetchall()
    # 'leave_requests' tablosundan, durumu 'Beklemede' olan tüm talepleri alır. Bu talepler, çalışanların adlarıyla birlikte listelenir.

    conn.close()
    # Veritabanı bağlantısını kapatır.

    return render_template('pending_requests.html', requests=requests)
    # Bu fonksiyon, admin panelinde bekleyen izin taleplerini gösterir.


@app.route('/employee/<int:id>', methods=('GET', 'POST'))
def employee_detail(id):

    if 'user_id' not in session:
        flash('Bu sayfayı görmek için lütfen giriş yapın.', 'warning')
        return redirect(url_for('login'))
        # Eğer kullanıcı giriş yapmamışsa, login sayfasına yönlendirir.
   
    if request.method == 'POST':
        start_date_str = request.form['start_date']
        end_date_str = request.form['end_date']
        # Formdan gelen başlangıç ve bitiş tarihlerini alır.
        
        if start_date_str and end_date_str:
            start_date = datetime.strptime(start_date_str, '%Y-%m-%d').date()
            end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
            # Tarihleri string formatından date formatına çevirir.
 
            if end_date < start_date:
                flash('Hata: Bitiş tarihi, başlangıç tarihinden önce olamaz!', 'danger')
                return redirect(url_for('employee_detail', id=id))
                # Eğer bitiş tarihi başlangıç tarihinden önceyse, hata mesajı gösterir.
            
            elif start_date < datetime.now().date():
                flash('Hata: Geçmiş bir tarih için izin talebi oluşturulamaz!', 'danger')
                return redirect(url_for('employee_detail', id=id))
                # Eğer başlangıç tarihi geçmiş bir tarih ise, hata mesajı gösterir.

            elif start_date == datetime.now().date():
                flash('Hata: Gün başladıktan sonra, bugün için izin talebi oluşturulamaz!', 'danger')
                return redirect(url_for('employee_detail', id=id))
                # Eğer başlangıç tarihi bugünün tarihi ise, hata mesajı gösterir.
            
            conn = get_db_connection()
            conn.execute('INSERT INTO leave_requests (employee_id, start_date, end_date) VALUES (?, ?, ?)',
                         (id, start_date_str, end_date_str))
            # Yeni bir izin talebi oluşturur ve veritabanına ekler.
            # Bu talep, çalışan ID'si, başlangıç tarihi ve bitiş tarihi ile birlikte kaydedilir.
            conn.commit()
            conn.close()
            # Veritabanı bağlantısını kapatır.

            flash('İzin talebiniz başarıyla yönetici onayına gönderildi!', 'success')
            return redirect(url_for('employee_detail', id=id))
            # Başarılı bir şekilde izin talebi oluşturulduğunda kullanıcıya mesaj gösterir ve aynı sayfaya yönlendirir.


    conn = get_db_connection()
    employee = conn.execute('SELECT * FROM employees WHERE id = ?', (id,)).fetchone()
    leave_requests = conn.execute('SELECT * FROM leave_requests WHERE employee_id = ? ORDER BY start_date DESC', (id,)).fetchall()
    # Çalışanın bilgilerini ve izin taleplerini alır.
    # 'leave_requests' tablosundan, çalışan ID'sine göre izin taleplerini alır ve başlangıç tarihine göre azalan sırada sıralar.
    # Bu, en son yapılan izin taleplerinin en üstte görünmesini sağlar.
    
    conn.close()
    
    if employee is None:
        return "Çalışan bulunamadı!", 404
    # Eğer çalışan bulunamazsa, 404 hata kodu ile hata mesajı gösterir.
    return render_template('employee_detail.html', employee=employee, requests=leave_requests)
    # Bu fonksiyon, belirli bir çalışanın detaylarını ve izin taleplerini gösterir.


@app.route('/handle_request/<int:request_id>', methods=['POST'])
def handle_request(request_id):

    conn = get_db_connection()
    action = request.form['action']

    if action == 'approve':
        leave_req = conn.execute('SELECT * FROM leave_requests WHERE id = ?', (request_id,)).fetchone()
        # Eğer 'Onayla' butonuna basıldıysa, izin talebini alır.
        
        if leave_req:
            start_date = datetime.strptime(leave_req['start_date'], '%Y-%m-%d').date()
            end_date = datetime.strptime(leave_req['end_date'], '%Y-%m-%d').date()
            requested_days = (end_date - start_date).days + 1
            # İzin talebinin başlangıç ve bitiş tarihlerini alır ve talep edilen gün sayısını hesaplar.

            conn.execute('UPDATE employees SET remaining_leave_days = remaining_leave_days - ? WHERE id = ?',
                         (requested_days, leave_req['employee_id']))
            # Çalışanın kalan izin günlerini günceller.

            conn.execute("UPDATE leave_requests SET status = 'Onaylandı' WHERE id = ?", (request_id,))
            flash('İzin talebi onaylandı.', 'success')
            # İzin talebinin durumunu 'Onaylandı' olarak günceller.

    elif action == 'reject':
        conn.execute("UPDATE leave_requests SET status = 'Reddedildi' WHERE id = ?", (request_id,))
        flash('İzin talebi reddedildi.', 'warning')
        # Eğer 'Reddet' butonuna basıldıysa, izin talebinin durumunu 'Reddedildi' olarak günceller.
    
    conn.commit()
    conn.close()
    
    return redirect(url_for('pending_requests'))
    # İzin taleplerinin yönetildiği sayfaya yönlendirir.

if __name__ == '__main__':
    app.run(debug=True)
=======
# Bu fonksiyon, ana sayfayı gösterir.
# Veritabanına bağlanır, 'employees' tablosundaki tüm çalışanları
# alır ve 'index.html' şablonuna gönderir.
# 'conn.execute' ile SQL sorgusu çalıştırılır ve 'fetchall()' ile
# tüm sonuçlar alınır. 'conn.close()' ile veritabanı bağlantısı kapatılır.


@app.route('/add', methods=('GET', 'POST'))
def add():
    # Eğer kullanıcı formu doldurup butona bastıysa (metod POST ise)
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']

        # Eğer ad ve soyad boş değilse veritabanına ekle
        if first_name and last_name:
            conn = get_db_connection()
            # Veritabanına bağlanır.
            conn.execute('INSERT INTO employees (first_name, last_name) VALUES (?, ?)',#VALUES (?, ?)
                         # ve (first_name, last_name) kullanımı, SQL Injection gibi güvenlik saldırılarını
                         # önleyen güvenli bir yöntemdir.
                            (first_name, last_name))
        
            conn.commit()
            conn.close()
            # İşlem bitince kullanıcıyı ana listeye ('index' fonksiyonuna) geri yönlendirir.
            return redirect(url_for('index')) #İşlem başarıyla bittikten sonra,
            #kullanıcıyı url_for('index') ile ana sayfanın (/) adresini bularak oraya geri yönlendirir.

    # Eğer sayfa ilk defa açılıyorsa (metod GET ise), sadece formu gösterir.
    return render_template('add.html')

@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    conn = get_db_connection() 
    conn.execute('DELETE FROM employees WHERE id = ?', (id,))
    # Bu fonksiyon, verilen id'ye sahip çalışanı veritabanından siler.
    # get_db_connection() fonksiyonu, veritabanına bağlanmak için
    # kullanılır ve bu fonksiyonun tanımlı olduğu varsayılır.'?' işareti, SQL sorgusunda yer tutucu olarak
    # kullanılır. Bu, SQL Injection gibi güvenlik açıklarını önler.

    
    # Değişikliği onayla ve kaydet.
    conn.commit()
    conn.close()
    
    # İşlem bitince kullanıcıyı ana listeye ('index' fonksiyonuna) geri yönlendir.
    return redirect(url_for('index'))

# Çalışan düzenleme sayfası. Hem formu göstermek (GET) hem de veriyi kaydetmek (POST) için.
@app.route('/edit/<int:id>', methods=('GET', 'POST'))
def edit(id):
    conn = get_db_connection()
    # Önce, hangi çalışanın düzenleneceğini ID'sine göre veritabanından buluruz.
    employee = conn.execute('SELECT * FROM employees WHERE id = ?', (id,)).fetchone()

    # Eğer kullanıcı formu doldurup "Kaydet" butonuna bastıysa...
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        
        if first_name and last_name:
            # Veritabanındaki kaydı yeni verilerle GÜNCELLER.
            conn.execute('UPDATE employees SET first_name = ?, last_name = ? WHERE id = ?',
                         (first_name, last_name, id))
            conn.commit()
            conn.close()
            # İşlem bitince ana listeye yönlendirir.
            return redirect(url_for('index'))
    
    # Eğer sayfa ilk açılıyorsa (GET), bulunan çalışanın bilgileriyle formu gösterir.
    conn.close()
    return render_template('edit.html', employee=employee)

    


if __name__ == '__main__':
    app.run(debug=True)
    # (debug=True) Kodda bir değişiklik yapıp dosyayı kaydettiğimizde,
    #sunucunun otomatik olarak yeniden başlamasını sağlar.
>>>>>>> 1f3887fda3cba44cb2ebbb6ed7c54152ba444a48
