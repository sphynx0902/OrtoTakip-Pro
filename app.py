import os
from routes.atolye import atolye_bp
from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename
from db import baglanti
import sqlite3
from routes.arsiv import arsiv_bp
from routes.hasta import hasta_bp

app = Flask(__name__)
app.register_blueprint(atolye_bp)
app.register_blueprint(hasta_bp)  

# Use environment variable in production, fallback to default for development
app.secret_key = os.environ.get('SECRET_KEY', 'gizli_anahtar_mülakat_için') 
app.register_blueprint(arsiv_bp)

UPLOAD_FOLDER = 'static/uploads' 
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)



def dosya_izin_kontrol(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- TABLO KURULUMU ---
def tablo_kur():
    conn = baglanti()
    conn.execute('''
        CREATE TABLE IF NOT EXISTS hastalar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ad_soyad TEXT NOT NULL,
            tc_kimlik TEXT NOT NULL,
            telefon TEXT,
            dogum_yili INTEGER,
            kategori TEXT, alt_kategori TEXT, ayakkabi_no INTEGER,
            toplam_tutar INTEGER DEFAULT 0,  -- YENİ: FİNANS
            alinan_odeme INTEGER DEFAULT 0,  -- YENİ: FİNANS
            notlar TEXT, resim_yolu TEXT,
            kayit_tarihi DATE NOT NULL,
            teslimat_tarihi DATE NOT NULL,
            durum TEXT DEFAULT 'Ölçü Alındı', 
            arsivlendi INTEGER DEFAULT 0  
        )
    ''')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS ajanda (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            tarih DATE NOT NULL,
            gorev TEXT NOT NULL,
            durum INTEGER DEFAULT 0
        )
    ''')
    # (Diğer CREATE TABLE kodlarının hemen altına, conn.commit() satırından önce ekle)
    try:
        # Veritabanını silmeden yeni sütun ekleyen hayat kurtarıcı kod!
        conn.execute("ALTER TABLE hastalar ADD COLUMN arandi INTEGER DEFAULT 0")
    except sqlite3.OperationalError:
        pass # Eğer sütun zaten varsa hata verme, sessizce geç.
    conn.commit()
    conn.close()
tablo_kur()

# --- ANA SAYFA ---
@app.route('/', methods=['GET', 'POST'])
def index():
    conn = baglanti()
    
    siralama_tercihi = request.args.get('sirala', 'yeni')
    if siralama_tercihi == 'acil':
        sorgu = "SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum != 'Teslim Edildi' ORDER BY teslimat_tarihi ASC"
    else:
        sorgu = "SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum != 'Teslim Edildi' ORDER BY id DESC"
        
    hastalar_db = conn.execute(sorgu).fetchall()
    conn.close()

    bugun = datetime.now().date()
    bu_pazartesi = bugun - timedelta(days=bugun.weekday())
    
    haftalik_program = {i: {"gun": ["Pzt","Sal","Çar","Per","Cum","Cmt","Paz"][i], "sayi": 0, "hastalar": [], "tarih": bu_pazartesi + timedelta(days=i)} for i in range(7)}
    hasta_listesi = []
    
    # İSTATİSTİK SÖZLÜĞÜ (toplam_tabanlik burada tanımlanıyor)
    istatistik = {"toplam_tabanlik": 0, "toplam_bekleyen": 0, "acil": 0}

    for veri in hastalar_db:
        h = dict(veri)
        teslim_tarihi = datetime.strptime(h['teslimat_tarihi'], '%Y-%m-%d').date()
        h['kalan_gun'] = (teslim_tarihi - bugun).days
        
        h['toplam_tutar'] = h['toplam_tutar'] or 0
        h['alinan_odeme'] = h['alinan_odeme'] or 0
        h['kalan_bakiye'] = h['toplam_tutar'] - h['alinan_odeme']
        
        # Sayaçlar
        istatistik["toplam_bekleyen"] += 1
        if 0 <= h['kalan_gun'] <= 2: 
            istatistik["acil"] += 1
            
        # TABANLIK SAYACI
        if h['kategori'] == 'Tabanlık': 
            istatistik["toplam_tabanlik"] += 1
            
        if bu_pazartesi <= teslim_tarihi <= (bu_pazartesi + timedelta(days=6)):
            haftalik_program[teslim_tarihi.weekday()]["sayi"] += 1
        
        hasta_listesi.append(h)

    return render_template('index.html', hastalar=hasta_listesi, istatistik=istatistik, haftalik_program=haftalik_program, bugun=bugun)
if __name__ == '__main__':
    # host='0.0.0.0' kodu ağdaki tüm cihazlara yayını açar!
    app.run(host='0.0.0.0', port=5000, debug=True)