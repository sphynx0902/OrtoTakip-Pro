from flask import Blueprint, render_template, request, redirect, url_for, flash
from db import baglanti

# 'arsiv_bp' adında yeni modülümüzü oluşturuyoruz
arsiv_bp = Blueprint('arsiv', __name__)
@arsiv_bp.route('/teslim_edilenler')
def teslim_edilenler():
    conn = baglanti()
    # Sadece teslim edilenleri ve en son teslim edilen en üstte olacak şekilde çek
    hastalar = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 0 AND durum = 'Teslim Edildi' ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('teslim_edilenler.html', hastalar=hastalar)

# --- YENİ: TOPLU ARŞİVLEME (CHECKBOX İLE) ---
@arsiv_bp.route('/toplu_arsivle', methods=['POST'])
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
    return redirect(url_for('arsiv.teslim_edilenler'))

# --- TAM YETKİLİ GÜNCELLEME EKRANI ---


# --- SİLME VE ARŞİV ---
@arsiv_bp.route('/arsiv')
def arsiv():
    conn = baglanti()
    hastalar = conn.execute("SELECT * FROM hastalar WHERE arsivlendi = 1 ORDER BY id DESC").fetchall()
    conn.close()
    return render_template('arsiv.html', hastalar=hastalar)

@arsiv_bp.route('/sil/<int:id>')
def sil(id):
    conn = baglanti()
    conn.execute('UPDATE hastalar SET arsivlendi = 1 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Kayıt arşive gönderildi.", "warning")
    return redirect(url_for('index'))

@arsiv_bp.route('/arsiv_geri_yukle/<int:id>')
def arsiv_geri_yukle(id):
    conn = baglanti()
    conn.execute('UPDATE hastalar SET arsivlendi = 0 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Kayıt başarıyla geri yüklendi.", "success")
    return redirect(url_for('arsiv.arsiv'))

@arsiv_bp.route('/tamamen_sil/<int:id>')
def tamamen_sil(id):
    conn = baglanti()
    conn.execute('DELETE FROM hastalar WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    flash("Kayıt KALICI olarak silindi.", "danger")
    return redirect(url_for('arsiv.arsiv'))