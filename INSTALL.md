# 🚀 Panduan Instalasi Virtual File System

## Prasyarat

Sebelum menjalankan aplikasi, pastikan sudah menginstall:
1. **Python 3.8 atau lebih baru**
2. **pip** (Python package manager)

---

## 📥 Instalasi Python (Windows)

### Cara 1: Download dari python.org
1. Kunjungi https://www.python.org/downloads/
2. Download Python 3.11 atau versi terbaru
3. **PENTING**: Saat install, centang "Add Python to PATH"
4. Ikuti wizard instalasi
5. Verifikasi instalasi:
   ```powershell
   python --version
   pip --version
   ```

### Cara 2: Via Microsoft Store
1. Buka Microsoft Store
2. Cari "Python 3.11"
3. Klik "Get" untuk install
4. Verifikasi di PowerShell:
   ```powershell
   python --version
   ```

---

## 📦 Setup Project

### 1. Extract/Clone Project
Pastikan struktur folder seperti ini:
```
virtual-file-system/
├── backend/
├── frontend/
├── requirements.txt
└── README.md
```

### 2. Install Dependencies

Buka **PowerShell** atau **Command Prompt** di folder project:

```powershell
cd virtual-file-system
pip install -r requirements.txt
```

Atau install manual:
```powershell
pip install Flask==3.0.0 flask-cors==4.0.0
```

### 3. Verifikasi Instalasi

Cek apakah Flask terinstall:
```powershell
python -c "import flask; print(flask.__version__)"
```

Seharusnya output: `3.0.0`

---

## ▶️ Menjalankan Aplikasi

### Langkah 1: Start Server

```powershell
cd backend\api
python app.py
```

Output yang diharapkan:
```
Starting Virtual File System Server...
VFS initialized with 1024 blocks
Total capacity: 4.00 MB

Server running at http://localhost:5000
 * Running on all addresses (0.0.0.0)
 * Running on http://127.0.0.1:5000
 * Running on http://192.168.x.x:5000
```

### Langkah 2: Akses GUI

Buka browser (Chrome, Firefox, Edge) dan akses:
```
http://localhost:5000
```

Anda akan melihat interface Virtual File System dengan:
- File Explorer di kiri
- Disk Usage statistics di kanan atas
- File Preview di tengah kanan
- Directory Tree di kanan bawah

---

## ✅ Testing Aplikasi

### Test 1: Membuat Folder
1. Klik tombol **"📁 New Folder"**
2. Masukkan nama: `documents`
3. Klik **Create**
4. Folder akan muncul di File Explorer dan Directory Tree

### Test 2: Membuat File
1. Klik tombol **"📄 New File"**
2. Masukkan nama: `test.txt`
3. Masukkan content: `Hello from Virtual File System!`
4. Klik **Create**
5. File akan muncul di list
6. Perhatikan **Disk Usage** bertambah

### Test 3: Navigasi
1. Double-click folder `documents` untuk masuk
2. Path berubah menjadi `/documents`
3. Klik tombol **"⬆️ Parent"** untuk kembali ke `/`

### Test 4: Edit File
1. Pada file `test.txt`, klik **Edit**
2. Ubah content
3. Klik **Save**
4. Klik **View** untuk verifikasi perubahan

### Test 5: Preview
1. Klik **View** pada file
2. Preview muncul di panel "File Preview"
3. Menampilkan nama, path, size, dan content

### Test 6: Rename
1. Klik **Rename** pada file/folder
2. Masukkan nama baru
3. Klik **Rename**
4. Verifikasi nama berubah di semua tampilan

### Test 7: Delete
1. Klik **Delete** pada file
2. Confirm dialog
3. File hilang dari list
4. **Disk Usage** berkurang

### Test 8: Persistensi
1. Buat beberapa file dan folder
2. Tutup server (Ctrl+C di terminal)
3. Jalankan ulang server
4. Refresh browser
5. **Data tetap ada!** (tersimpan di `vfs_state.json`)

---

## 🔧 Troubleshooting

### ❌ Error: "Module not found: flask"
**Solusi:**
```powershell
pip install Flask flask-cors
```

### ❌ Error: "Address already in use" (Port 5000)
**Solusi:** Ganti port di `backend/api/app.py` baris terakhir:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```
Lalu akses: `http://localhost:5001`

### ❌ Error: CORS Policy
**Solusi:** Pastikan `flask-cors` terinstall:
```powershell
pip show flask-cors
```

### ❌ GUI tidak muncul / blank page
**Solusi:**
1. Cek console browser (F12) untuk error
2. Pastikan server running (cek terminal)
3. Clear browser cache (Ctrl+Shift+Delete)
4. Coba browser lain

### ❌ File tidak tersimpan setelah restart
**Solusi:**
1. Cek apakah file `backend/api/vfs_state.json` terbuat
2. Cek permission write di folder tersebut
3. Jalankan PowerShell/CMD sebagai Administrator

---

## 📱 Akses dari Device Lain (Optional)

Jika ingin akses dari HP/laptop lain di jaringan yang sama:

1. Cek IP komputer server:
   ```powershell
   ipconfig
   ```
   Cari `IPv4 Address` (misal: 192.168.1.100)

2. Di device lain, akses:
   ```
   http://192.168.1.100:5000
   ```

3. **Note:** Firewall Windows mungkin perlu dibuka untuk port 5000

---

## 🎓 Tips untuk Presentasi UAS

### Persiapan Demo:
1. ✅ Test semua fitur sebelum presentasi
2. ✅ Siapkan skenario demo (create, edit, delete)
3. ✅ Screenshot hasil untuk backup jika live demo gagal
4. ✅ Pahami konsep: Block Allocation, INode, Directory Hierarchy

### Penjelasan Teknis:
1. **Block Allocation**: Jelaskan bagaimana file dibagi ke blocks (4KB per block)
2. **INode System**: Tunjukkan metadata (timestamps, size, permissions)
3. **Disk Usage**: Real-time update saat create/delete
4. **Persistensi**: Demo restart server, data tetap ada
5. **REST API**: Tunjukkan Postman/curl request (optional)

### Poin Plus:
- Buka file `backend/vfs/filesystem.py` → Jelaskan algoritma path resolution
- Tunjukkan `vfs_state.json` → Explain serialization
- Demo via API (curl/Postman) sebagai bonus

---

## 📞 Checklist Sebelum Presentasi

- [ ] Python terinstall (versi 3.8+)
- [ ] Dependencies terinstall (Flask, flask-cors)
- [ ] Server bisa jalan tanpa error
- [ ] GUI bisa diakses di browser
- [ ] Semua fitur berfungsi (create, edit, delete, rename)
- [ ] Disk usage statistics update dengan benar
- [ ] Data persist setelah restart
- [ ] Paham konsep VFS, Block Allocation, INode
- [ ] Siapkan penjelasan kode utama
- [ ] Screenshot backup

---

## 🎯 Cara Menghentikan Server

Tekan **Ctrl + C** di terminal/PowerShell tempat server berjalan.

Data akan otomatis tersimpan di `vfs_state.json` dan bisa di-load lagi saat server dijalankan ulang.

---

## 📚 Resource Tambahan

- Flask Documentation: https://flask.palletsprojects.com/
- Python OS Module: https://docs.python.org/3/library/os.html
- File System Concepts: https://en.wikipedia.org/wiki/File_system

---

**Good luck untuk UAS! 🚀**
