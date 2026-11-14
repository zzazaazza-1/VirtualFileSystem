# 🗂️ Virtual File System (VFS)

Simulasi File System dengan Block Allocation dan GUI berbasis Web untuk project UAS.

## 📋 Deskripsi

Virtual File System adalah simulasi lengkap dari file system yang mencakup:
- **Block Allocation**: Alokasi blok disk virtual untuk penyimpanan file
- **INode System**: Metadata struktur untuk file dan direktori
- **Hierarchical Directory**: Struktur direktori bertingkat seperti file system asli
- **Web-based GUI**: Interface web yang interaktif untuk mengelola VFS

## ✨ Fitur Utama

### Backend (Python Flask)
- ✅ Virtual Disk dengan block allocation (1024 blocks x 4KB)
- ✅ INode system untuk metadata file/directory
- ✅ Operasi CRUD lengkap (Create, Read, Update, Delete)
- ✅ Struktur direktori hierarkis
- ✅ Persistensi data (save/load VFS state)
- ✅ REST API endpoints

### Frontend (Web GUI)
- ✅ File Explorer dengan navigasi direktori
- ✅ Visualisasi penggunaan disk (usage bar & statistics)
- ✅ Preview konten file real-time
- ✅ Directory tree visualization
- ✅ Create, edit, rename, delete file/folder
- ✅ Responsive design dengan dark theme

## 🏗️ Arsitektur

```
virtual-file-system/
├── backend/
│   ├── vfs/                  # Core VFS Engine
│   │   ├── disk.py          # Virtual disk & block allocation
│   │   ├── inode.py         # INode metadata structure
│   │   ├── filesystem.py    # VFS manager utama
│   │   └── __init__.py
│   └── api/
│       └── app.py           # Flask REST API
├── frontend/
│   ├── templates/
│   │   └── index.html       # Main HTML page
│   └── static/
│       ├── css/
│       │   └── style.css    # Styling
│       └── js/
│           └── app.js       # Frontend logic
├── requirements.txt
└── README.md
```

## 🚀 Cara Menjalankan

### 1. Install Dependencies

```bash
cd virtual-file-system
pip install -r requirements.txt
```

### 2. Jalankan Server

```bash
cd backend/api
python app.py
```

Server akan berjalan di: **http://localhost:5000**

### 3. Akses GUI

Buka browser dan akses: **http://localhost:5000**

## 📡 API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stats` | Statistik VFS (disk usage, file count, dll) |
| GET | `/api/tree` | Struktur directory tree |
| GET | `/api/list?path=/` | List isi direktori |
| POST | `/api/mkdir` | Buat direktori baru |
| POST | `/api/create` | Buat file baru |
| GET | `/api/read?path=/file.txt` | Baca konten file |
| POST | `/api/write` | Update konten file |
| DELETE | `/api/delete` | Hapus file/direktori |
| POST | `/api/rename` | Rename file/direktori |
| POST | `/api/reset` | Reset VFS ke state awal |

## 💻 Contoh Penggunaan API

### Membuat File Baru
```bash
curl -X POST http://localhost:5000/api/create \
  -H "Content-Type: application/json" \
  -d '{"path": "/test.txt", "content": "Hello World"}'
```

### Membuat Direktori
```bash
curl -X POST http://localhost:5000/api/mkdir \
  -H "Content-Type: application/json" \
  -d '{"path": "/documents"}'
```

### Membaca File
```bash
curl http://localhost:5000/api/read?path=/test.txt
```

### Menghapus File
```bash
curl -X DELETE http://localhost:5000/api/delete \
  -H "Content-Type: application/json" \
  -d '{"path": "/test.txt"}'
```

## 🔍 Konsep OS yang Diimplementasikan

### 1. Block Allocation
- Total 1024 blocks dengan ukuran 4KB per block
- 10 blocks pertama reserved untuk system/metadata
- Alokasi dinamis untuk file baru
- Free space management

### 2. INode System
- Setiap file/direktori memiliki unique INode ID
- Metadata: name, type, size, timestamps, permissions
- Block pointers untuk file data
- Parent-child relationship untuk direktori

### 3. Directory Hierarchy
- Root directory sebagai entry point
- Nested directories support
- Path resolution dengan traversal

### 4. File Operations
- Create, Read, Update, Delete (CRUD)
- Rename dan Move (via parent relationship)
- Content storage (simplified in-memory)

### 5. Persistensi
- Serialisasi VFS state ke JSON
- Auto-save setiap operasi
- Load state saat startup

## 📊 Statistik yang Ditampilkan

- **Disk Usage**: Visualisasi penggunaan disk dalam persen
- **Space Info**: Used, Free, Total space dalam MB
- **File Count**: Total jumlah file dalam VFS
- **Directory Count**: Total jumlah direktori
- **Block Usage**: Jumlah block yang digunakan

## 🎨 Fitur GUI

1. **File Explorer**
   - Navigasi direktori dengan breadcrumb path
   - List files dengan icon, size, dan timestamp
   - Quick actions: Open, View, Edit, Rename, Delete

2. **Disk Usage Panel**
   - Visual progress bar dengan persentase
   - Breakdown used/free/total space
   - Real-time block statistics

3. **File Preview**
   - Preview konten file tanpa edit
   - File information display
   - Auto-escape untuk konten aman

4. **Directory Tree**
   - Hierarchical tree visualization
   - Click to navigate
   - Expandable folders

5. **Modals**
   - Create file/directory dengan content editor
   - Edit file dengan syntax preservation
   - Rename dengan validation

## 🧪 Testing

### Test Manual via GUI:

1. **Create Directory**
   - Klik "New Folder" → masukkan nama → Create
   - Verifikasi muncul di file list dan tree

2. **Create File**
   - Klik "New File" → masukkan nama dan content → Create
   - Verifikasi file muncul dan disk usage bertambah

3. **Edit File**
   - Klik "Edit" pada file → ubah content → Save
   - Verifikasi preview menampilkan content baru

4. **Navigate Directory**
   - Double-click folder untuk masuk
   - Klik "Parent" untuk kembali
   - Verifikasi path berubah di breadcrumb

5. **Delete Item**
   - Klik "Delete" → Confirm
   - Verifikasi item hilang dan disk usage berkurang

6. **Rename**
   - Klik "Rename" → masukkan nama baru → Rename
   - Verifikasi nama berubah di semua tampilan

### Test via API:

```bash
# Test create file
curl -X POST http://localhost:5000/api/create \
  -H "Content-Type: application/json" \
  -d '{"path": "/readme.txt", "content": "Test content"}'

# Test read
curl http://localhost:5000/api/read?path=/readme.txt

# Test stats
curl http://localhost:5000/api/stats
```

## 🔧 Troubleshooting

### Port 5000 sudah digunakan?
Edit `app.py` dan ganti port:
```python
app.run(debug=True, host='0.0.0.0', port=5001)
```

### CORS Error?
Pastikan `flask-cors` sudah terinstall:
```bash
pip install flask-cors
```

### VFS state tidak tersimpan?
Cek permission write di direktori `backend/api/` untuk file `vfs_state.json`

## 📝 Catatan Presentasi UAS

### Highlight Points:
1. **Block Allocation System** - Demonstrasikan bagaimana file mengalokasikan blocks
2. **INode Metadata** - Jelaskan struktur INode dan relationship
3. **Disk Usage Visualization** - Tunjukkan real-time update saat create/delete
4. **Directory Hierarchy** - Demo navigasi dan tree structure
5. **Persistensi** - Matikan server, restart, data tetap ada

### Demo Flow:
1. Show empty VFS → Explain initial state
2. Create directory structure (documents, images, etc)
3. Create files dengan berbagai ukuran
4. Show disk usage increasing
5. Navigate directories → Show tree sync
6. Edit file → Show preview update
7. Delete files → Show space reclaimed
8. Explain block allocation in background

## 👨‍💻 Developer

Project UAS - Virtual File System Simulation

## 📄 Lisensi

Educational Project - Free to use and modify
