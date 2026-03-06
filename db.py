# --- VERİTABANI BAĞLANTISI ---
import sqlite3
def baglanti():
    # İsmi v3 yaptık, böylece tertemiz yeni bir dosya oluşacak!
    conn = sqlite3.connect('klinik_v3.db') 
    conn.row_factory = sqlite3.Row
    return conn