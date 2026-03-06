from flask import Blueprint, render_template, request, flash, redirect, url_for
from db import baglanti
from datetime import datetime

# 'atolye_bp' adında bir Blueprint (modül) tanımlıyoruz
atolye_bp = Blueprint('atolye', __name__)

# --- ATÖLYE VE ÜRETİM KODLARI BURAYA GELECEK ---
@atolye_bp.route('/atolye')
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
@atolye_bp.route('/hizli_teslim/<int:id>')
def hizli_teslim(id):
    conn = baglanti()
    conn.execute("UPDATE hastalar SET durum = 'Teslim Edildi' WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    flash("İşlem başarıyla teslim edildi olarak güncellendi!", "success")
    return redirect(request.referrer or url_for('index'))
# --- ARANDI / ARANMADI BUTONU ---
@atolye_bp.route('/arandi_isaretle/<int:id>')
def arandi_isaretle(id):
    conn = baglanti()
    # Hastanın şu anki arandı durumunu bul
    hasta = conn.execute("SELECT arandi FROM hastalar WHERE id = ?", (id,)).fetchone()
    # 0 ise 1 yap, 1 ise 0 yap (Aç/Kapat mantığı)
    yeni_durum = 1 if hasta['arandi'] == 0 else 0
    
    conn.execute("UPDATE hastalar SET arandi = ? WHERE id = ?", (yeni_durum, id))
    conn.commit()
    conn.close()
    return redirect(request.referrer or url_for('atolye.atolye'))  # Kaldığı sayfaya geri dön

@atolye_bp.route('/ajanda_ekle', methods=['POST'])
def ajanda_ekle():
    conn = baglanti()
    conn.execute('INSERT INTO ajanda (tarih, gorev) VALUES (?, ?)', (request.form['tarih'], request.form['gorev']))
    conn.commit()
    conn.close()
    return redirect(url_for('atolye.atolye'))

@atolye_bp.route('/ajanda_tamamla/<int:id>')
def ajanda_tamamla(id):
    conn = baglanti()
    conn.execute('UPDATE ajanda SET durum = 1 WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('atolye.atolye'))