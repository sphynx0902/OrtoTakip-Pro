import os
from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app
from werkzeug.utils import secure_filename
import app
from db import baglanti

# Blueprint modülümüzü oluşturuyoruz
hasta_bp = Blueprint('hasta', __name__)

# Dosya yükleme güvenlik kuralımız (app.py'de hata vermemesi için buraya aldık)
def dosya_izin_kontrol(dosya_adi):
    izin_verilenler = {'png', 'jpg', 'jpeg', 'pdf'}
    return '.' in dosya_adi and dosya_adi.rsplit('.', 1)[1].lower() in izin_verilenler

# --- KESTİĞİN ROUTE KODLARINI (ekle, guncelle vb.) BURANIN ALTINA YAPIŞTIRABİLİRSİN ---


# --- HASTA İŞLEMLERİ (EKLE, GÜNCELLE, DETAY vb.) BURAYA GELECEK ---
@hasta_bp.route('/ekle', methods=['GET', 'POST'])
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
                    dosya.save(os.path.join(current_app.config['UPLOAD_FOLDER'], dosya_adi))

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

@hasta_bp.route('/guncelle/<int:id>', methods=['GET', 'POST'])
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
@hasta_bp.route('/detay/<int:id>')
def detay(id):
    conn = baglanti()
    hasta = conn.execute('SELECT * FROM hastalar WHERE id = ?', (id,)).fetchone()
    conn.close()
    return render_template('detay.html', h=hasta)