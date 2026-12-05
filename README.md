# PyVFS Web

PyVFS Web adalah simulasi **Virtual File System** berbasis web untuk mempelajari cara kerja file system pada sistem operasi. Aplikasi menyediakan virtual disk, inode, block allocation, struktur direktori, persistensi data, REST API, serta antarmuka file manager modern.

## Tujuan dan Fungsi

Project ini dibuat untuk:

- memahami konsep virtual disk dan alokasi blok;
- memahami inode serta metadata file dan folder;
- mempraktikkan struktur direktori bertingkat;
- mengimplementasikan operasi file system melalui REST API;
- menyediakan GUI web untuk mengelola file secara mudah;
- menampilkan penggunaan disk dan metadata secara real-time.

PyVFS tidak mengubah file asli di komputer. Semua file disimpan di virtual disk milik aplikasi.

## Fitur

### Operasi File System

- Format/reset virtual disk
- Membuat folder (`mkdir`)
- Membuat file dan menulis isi (`create/write`)
- Membaca isi file (`read/cat`)
- Melihat isi direktori (`ls/dir`)
- Menghapus file atau folder secara recursive (`delete/rm`)
- Menyalin file/folder (`copy`)
- Memindahkan file/folder (`move`)
- Melihat metadata dan statistik disk (`info/stat`)
- File dan folder boleh memiliki nama sama dalam satu parent

### Fitur GUI

- Login dan isolasi virtual disk per user
- Dashboard file explorer berbasis web
- Navigasi folder dengan breadcrumb
- Search file
- Preview file teks dan gambar
- Upload file teks maupun binary/media
- Download file binary
- Edit file teks
- Rename file/folder
- Favorites untuk file/folder
- Context menu melalui tombol tiga titik
- Copy/paste dengan nama duplikat otomatis (`- Copy`)
- Dialog pemindahan dengan pilihan folder saja
- Statistik jumlah file, folder, blok, dan penggunaan disk
- Layout responsive dengan tema terang bergaya Cloudnest

## Teknologi

- **Python 3.8+** — bahasa backend
- **Flask** — web server dan REST API
- **Flask-CORS** — dukungan akses API dari browser
- **HTML5** — struktur halaman
- **CSS3** — layout dan styling responsive
- **JavaScript vanilla** — interaksi GUI dan API client
- **JSON** — persistensi state virtual disk
- **Git/GitHub** — version control dan distribusi project

## Struktur Project

```text
VirtualFileSystem/
├── backend/
│   ├── api/
│   │   └── app.py              # Flask server dan endpoint REST API
│   ├── vfs/
│   │   ├── disk.py             # Virtual disk dan block allocation
│   │   ├── inode.py            # Model inode dan metadata
│   │   └── filesystem.py       # Operasi utama virtual file system
│   └── test_*.py               # Pengujian VFS
├── frontend/
│   ├── templates/
│   │   └── index.html          # Struktur halaman GUI
│   └── static/
│       ├── css/style.css       # Styling dan layout
│       └── js/app.js           # State GUI dan API client
├── requirements.txt            # Dependency Python
├── run_server.bat              # Startup script Windows
├── run_server.ps1              # Startup script PowerShell
├── README.md                   # Dokumentasi project
└── .gitignore                  # File lokal yang tidak di-upload
```

Data runtime seperti JSON virtual disk, password, `__pycache__`, dan file lokal tidak disimpan di repository public.

## Konsep Sistem Operasi

### Virtual Disk dan Block Allocation

Virtual disk dibagi menjadi blok berukuran tetap. Saat file dibuat atau diubah, sistem mengalokasikan blok yang tersedia. Saat file dihapus, blok dikembalikan ke ruang kosong. Statistik penggunaan disk dihitung dari blok yang terpakai.

### INode

Setiap file dan folder memiliki inode yang menyimpan metadata, antara lain:

- inode ID;
- nama dan tipe node;
- parent ID;
- ukuran;
- waktu dibuat dan diubah;
- blok yang dialokasikan;
- isi file;
- daftar child untuk folder;
- status favorite.

### Struktur Direktori

Folder menggunakan relasi parent-child. Path diselesaikan dengan traversal dari root. Implementasi mendukung folder bertingkat serta file dan folder dengan nama sama karena resolusi path mempertimbangkan tipe node.

### Persistensi

State virtual disk diserialisasi ke JSON lokal setelah perubahan. Saat aplikasi dijalankan kembali, state user dimuat kembali. File data runtime diabaikan oleh Git agar data pribadi tidak masuk repository.

## Menjalankan Project

### Prasyarat

- Python 3.8 atau lebih baru
- pip

### Instalasi

```powershell
git clone https://github.com/zzazaazza-1/VirtualFileSystem.git
cd VirtualFileSystem
py -m pip install -r requirements.txt
```

### Menjalankan Server

Windows:

```powershell
py backend\api\app.py
```

Atau gunakan:

```powershell
.\run_server.ps1
```

Buka browser:

```text
http://localhost:5000
```

Akun baru dibuat otomatis saat login pertama. Setiap user memiliki virtual disk terpisah.

## API Utama

| Method | Endpoint | Fungsi |
|---|---|---|
| GET | `/api/auth/me` | Cek sesi login |
| POST | `/api/auth/login` | Login atau membuat user |
| GET | `/api/list` | Melihat isi folder |
| GET | `/api/tree` | Mendapatkan struktur folder |
| GET | `/api/stats` | Statistik disk dan inode |
| POST | `/api/mkdir` | Membuat folder |
| POST | `/api/create` | Membuat file |
| GET | `/api/read` | Membaca isi file |
| POST | `/api/write` | Mengubah isi file |
| POST | `/api/delete` | Menghapus file/folder |
| POST | `/api/copy` | Menyalin file/folder |
| POST | `/api/move` | Memindahkan file/folder |
| POST | `/api/rename` | Mengganti nama |
| GET | `/api/metadata` | Membaca metadata |
| GET/POST | `/api/favorites` | Mengelola favorites |
| POST | `/api/reset` | Reset virtual disk |

## Pengujian

Jalankan test dari root project:

```powershell
py -m pytest backend
```

Atau jalankan file test individual:

```powershell
py backend\test_vfs.py
py backend\test_copy_move.py
py backend\test_same_name_file_folder.py
```

## Alur Demo

1. Login ke aplikasi.
2. Buat folder dan file teks.
3. Buka file untuk melihat isi.
4. Edit dan simpan isi file.
5. Buka menu tiga titik untuk melihat metadata.
6. Upload file atau gambar.
7. Tandai file sebagai favorite.
8. Copy/paste atau pindahkan file ke folder lain.
9. Hapus file dan tunjukkan blok disk yang kembali tersedia.
10. Restart server untuk menunjukkan persistensi.

## Catatan Keamanan

Repository ini tidak menyimpan data runtime user. Jangan commit:

```text
backend/api/data/*.json
backend/api/vfs_state.json
__pycache__/
*.pyc
```

## Lisensi

Educational project untuk pembelajaran sistem operasi dan pengembangan aplikasi web.
