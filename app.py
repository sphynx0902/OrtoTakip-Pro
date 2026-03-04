import os
from flask import Flask, render_template, request, redirect, url_for, flash
import sqlite3
from datetime import datetime, timedelta
from werkzeug.utils import secure_filename

app = Flask(__name__)
# Use environment variable in production, fallback to default for development
app.secret_key = os.environ.get('SECRET_KEY', 'gizli_anahtar_mülakat_için') 

UPLOAD_FOLDER = 'static/uploads' 
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'pdf'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# --- VERİTABANI BAĞLANTISI ---
def baglanti():
    # İsmi v3 yaptık, böylece tertemiz yeni bir dosya oluşacak!
    conn = sqlite3.connect('klinik_v3.db') 
    conn.row_factory = sqlite3.Row
    return conn

def dosya_izin_kontrol(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# --- TABLO KURULUMU (FİNANS SÜTUNLARI EKLENDİ) ---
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
# --- YENİ: TESLİM EDİLENLER SAYFASI ---
@app.route('/teslim_edilenler')
def teslim_edilenler():
    conn = baglanti()
    # Sadece teslim edilenleri ve en son teslim edilen en üstte olacak şekilde çek
    hastalar = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum = 'Teslim Edildi' ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('teslim_edilenler.html', hastalar=hastalar)

# --- YENİ: TOPLU ARŞİVLEME (CHECKBOX İLE) ---
@app.route('/toplu_arsivle', methods=['POST'])
def toplu_arsivle():
    secilen_idler = request.form.getlist('secilenler') # HTML'den gelen kutucukların ID'leri
    if secilen_idler:
        conn = baglanti()
        for h_id in secilen_idler:
            conn.execute('UPDATE hastalar SET arsivlendi = 1 WHERE id = ?', (h_id,))
        conn.commit()
        conn.close()
        flash(f"{len(secilen_idler)} adet kayıt başarıyla arşive gönderildi.", "success")
    else:
        flash("Lütfen silmek için en az bir kayıt seçin.", "warning")
    return redirect(url_for('teslim_edilenler'))
# --- DİĞER ROTALAR (AJANDA, ATÖLYE, HIZLI TESLİM) ---
# --- ATÖLYE PANOSU ---
@app.route('/atolye')
def atolye():
    conn = baglanti()
    
    # 1. Kutu: Ajanda
    ajanda_gorevleri = conn.execute("SELECT * FROM ajanda WHERE durum = 0 ORDER BY tarih ASC").fetchall()
    
    # 2. Kutu: Üretim (Sadece Tabanlık OLMAYANLAR)
    agir_uretim = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum IN ('Ölçü Alındı', 'Üretimde') AND kategori != 'Tabanlık' ORDER BY teslimat_tarihi ASC").fetchall()
    
    # 3. Kutu: Tabanlık (Tabanlıkları Prova da yapsan, Üretimde de yapsan SADECE BURADA ÇIKAR)
    tabanlik_uretim = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum IN ('Ölçü Alındı', 'Üretimde', 'Prova') AND kategori = 'Tabanlık' ORDER BY teslimat_tarihi ASC").fetchall()
    
    # 4. Kutu: Prova (Tabanlık OLMAYANLAR ve sadece Prova olanlar)
    teslimat_bekleyenler = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum = 'Prova' AND kategori != 'Tabanlık' ORDER BY kategori ASC, teslimat_tarihi ASC").fetchall()
    
    conn.close()
    
    return render_template('atolye.html', 
                           ajanda=ajanda_gorevleri, 
                           agir_uretim=agir_uretim, 
                           tabanlik=tabanlik_uretim, 
                           teslimat=teslimat_bekleyenler,
                           bugun=datetime.now().date().strftime('%Y-%m-%d'))
@app.route('/hizli_teslim/<int:id>')
def hizli_teslim(id):
    conn = baglanti()
    conn.execute("UPDATE hastalar SET durum = 'Teslim Edildi' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("İşlem başarıyla teslim edildi olarak güncellendi!", "success")
    return redirect(request.referrer or url_for('index'))
# --- ARANDI / ARANMADI BUTONU ---
@app.route('/arandi_isaretle/<int:id>')
def arandi_isaretle(id):
    conn = baglanti()
    # Hastanın şu anki arandı durumunu bul
    hasta = conn.execute("SELECT arandi FROM hastalar WHERE id = ?", (id,)).fetchone()
    # 0 ise 1 yap, 1 ise 0 yap (Aç/Kapat mantığı)
    yeni_durum = 1 if hasta['arandi'] == 0 else 0
    
    conn.execute("UPDATE hastalar SET arandi = ? WHERE id = ?", (yeni_durum, id))
    conn.commit()
    conn.close()
    return redirect(request.referrer or url_for('atolye')) # Kaldığı sayfaya geri dön

@app.route('/ajanda_ekle', methods=['POST'])
def ajanda_ekle():
    conn = baglanti()
    conn.execute('INSERT INTO ajanda (tarih, gorev) VALUES (?, ?)', (request.form['tarih'], request.form['gorev']))
    conn.commit()
    conn.close()
    return redirect(url_for('atolye'))

@app.route('/ajanda_tamamla/<int:id>')
def ajanda_tamamla(id):
    conn = baglanti()
    conn.execute('UPDATE ajanda SET durum = 1 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('atolye'))

# --- YENİ KAYIT (FİNANS EKLENDİ) ---
# --- YENİ KAYIT (VERİ KAYBINI ÖNLEYEN SİSTEM) ---
@app.route('/ekle', methods=['GET', 'POST'])
def ekle():
    if request.method == 'POST':
        tc = request.form['tc_kimlik']
        
        # HATA DURUMU: Verileri kaybetmeden formu dolu geri gönder
        if len(tc) != 11 or not tc.isdigit():
            flash("HATA: TC Kimlik Numarası 11 haneli ve rakam olmalıdır!", "danger")
            return render_template('ekle.html', form_data=request.form)

        try:
            ad = request.form['ad_soyad']
            tel = request.form['telefon']
            d_yili = request.form.get('dogum_yili')
            kat = request.form['kategori']
            alt_kat = request.form.get('alt_kategori')
            ayak_no = request.form.get('ayakkabi_no')
            
            tutar = request.form.get('toplam_tutar', 0)
            odeme = request.form.get('alinan_odeme', 0)
            tutar = int(tutar) if tutar else 0
            odeme = int(odeme) if odeme else 0

            notlar = request.form['notlar']
            tarih = request.form['teslimat_tarihi']
            kayit_tarihi = datetime.now().date().strftime('%Y-%m-%d')
            
            dosya_adi = None
            if 'resim' in request.files:
                dosya = request.files['resim']
                if dosya and dosya_izin_kontrol(dosya.filename):
                    dosya_adi = secure_filename(f"{tc}_{dosya.filename}")
                    dosya.save(os.path.join(app.config['UPLOAD_FOLDER'], dosya_adi))

            conn = baglanti()
            # ÖNEMLİ: Tabloyu klinik_v3.db olarak değiştirdiysen, buradaki bağlantı ona gidecektir.
            conn.execute('''INSERT INTO hastalar (ad_soyad, tc_kimlik, telefon, dogum_yili, kategori, alt_kategori, ayakkabi_no, toplam_tutar, alinan_odeme, notlar, resim_yolu, kayit_tarihi, teslimat_tarihi) 
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''', 
                            (ad, tc, tel, d_yili, kat, alt_kat, ayak_no, tutar, odeme, notlar, dosya_adi, kayit_tarihi, tarih))
            conn.commit()
            conn.close()
            flash("Kayıt Başarılı!", "success")
            return redirect(url_for('index'))
            
        except Exception as e:
            flash(f"Bir hata oluştu: {e}", "danger")
            return render_template('ekle.html', form_data=request.form) # Hata olsa bile veriyi koru!

    # GET isteği (sayfa ilk açıldığında boş form gönder)
    return render_template('ekle.html', form_data={})

# --- GÜNCELLEME (FİNANS EKLENDİ) ---
# --- TAM YETKİLİ GÜNCELLEME EKRANI ---
@app.route('/guncelle/<int:id>', methods=['GET', 'POST'])
def guncelle(id):
    conn = baglanti()
    if request.method == 'POST':
        # Formdaki tüm güncel verileri çekiyoruz
        ad = request.form['ad_soyad']
        tc = request.form['tc_kimlik']
        tel = request.form['telefon']
        d_yili = request.form.get('dogum_yili')
        
        kat = request.form['kategori']
        alt_kat = request.form.get('alt_kategori')
        ayak_no = request.form.get('ayakkabi_no')
        
        tutar = request.form.get('toplam_tutar', 0)
        odeme = request.form.get('alinan_odeme', 0)
        
        notlar = request.form['notlar']
        kayit_tarihi = request.form['kayit_tarihi'] # Kayıt tarihi de artık güncellenebilir!
        teslim_tarihi = request.form['teslimat_tarihi']
        durum = request.form['durum']

        # Veritabanındaki HER ŞEYİ güncelliyoruz
        conn.execute('''
            UPDATE hastalar 
            SET ad_soyad=?, tc_kimlik=?, telefon=?, dogum_yili=?, 
                kategori=?, alt_kategori=?, ayakkabi_no=?, 
                toplam_tutar=?, alinan_odeme=?, notlar=?, 
                kayit_tarihi=?, teslimat_tarihi=?, durum=? 
            WHERE id=?
        ''', (ad, tc, tel, d_yili, kat, alt_kat, ayak_no, tutar, odeme, notlar, kayit_tarihi, teslim_tarihi, durum, id))
        
        conn.commit()
        conn.close()
        flash("Hastanın tüm bilgileri başarıyla güncellendi!", "success")
        return redirect(url_for('index'))
        
    # Sayfa ilk açıldığında hastanın mevcut bilgilerini dolu getir
    hasta = conn.execute('SELECT * FROM hastalar WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('guncelle.html', h=hasta)

# --- SİLME VE ARŞİV ---
@app.route('/arsiv')
def arsiv():
    conn = baglanti()
    hastalar = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 1 ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('arsiv.html', hastalar=hastalar)

@app.route('/sil/<int:id>')
def sil(id):
    conn = baglanti()
    conn.execute('UPDATE hastalar SET arsivlendi = 1 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Kayıt arşive gönderildi.", "warning")
    return redirect(url_for('index'))

@app.route('/arsiv_geri_yukle/<int:id>')
def arsiv_geri_yukle(id):
    conn = baglanti()
    conn.execute('UPDATE hastalar SET arsivlendi = 0 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Kayıt başarıyla geri yüklendi.", "success")
    return redirect(url_for('arsiv'))

@app.route('/tamamen_sil/<int:id>')
def tamamen_sil(id):
    conn = baglanti()
    conn.execute('DELETE FROM hastalar WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Kayıt KALICI olarak silindi.", "danger")
    return redirect(url_for('arsiv'))

@app.route('/detay/<int:id>')
def detay(id):
    conn = baglanti()
    hasta = conn.execute('SELECT * FROM hastalar WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('detay.html', h=hasta)

if __name__ == '__main__':
    # host='0.0.0.0' kodu ağdaki tüm cihazlara yayını açar!
    app.run(host='0.0.0.0', port=5000, debug=True)