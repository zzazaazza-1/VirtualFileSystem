# 📂 Struktur Project Virtual File System

```
virtual-file-system/
│
├── 📄 README.md                     # Dokumentasi utama project
├── 📄 INSTALL.md                    # Panduan instalasi lengkap
├── 📄 PROJECT_STRUCTURE.md          # File ini - penjelasan struktur
├── 📄 requirements.txt              # Python dependencies
├── 📄 run_server.bat               # Windows batch script untuk run server
├── 📄 run_server.ps1               # PowerShell script untuk run server
│
├── 📁 backend/                      # Backend Python
│   ├── 📄 test_vfs.py              # Test script untuk VFS
│   │
│   ├── 📁 vfs/                      # Core VFS Engine
│   │   ├── 📄 __init__.py          # Package initialization
│   │   ├── 📄 disk.py              # Virtual Disk & Block Allocation
│   │   ├── 📄 inode.py             # INode System (metadata)
│   │   └── 📄 filesystem.py        # VFS Manager (operasi file system)
│   │
│   └── 📁 api/                      # Flask REST API
│       ├── 📄 app.py               # Flask application & endpoints
│       └── 📄 vfs_state.json       # VFS state file (auto-generated)
│
└── 📁 frontend/                     # Frontend Web GUI
    ├── 📁 templates/
    │   └── 📄 index.html           # Main HTML page
    │
    └── 📁 static/
        ├── 📁 css/
        │   └── 📄 style.css        # Styling & layout
        │
        └── 📁 js/
            └── 📄 app.js           # Frontend logic & API calls
```

---

## 📝 Penjelasan File Penting

### Backend Core (vfs/)

#### 1. `disk.py` - Virtual Disk Management
**Fungsi utama:**
- Class `VirtualDisk` untuk simulasi disk fisik
- Block allocation table (bitmap)
- Alokasi dan pembebasan blocks
- Tracking disk usage (used/free space)
- Serialization untuk persistensi

**Konsep OS:**
- Block-level storage management
- Free space management
- Bitmap allocation

**Ukuran default:**
- 1024 blocks
- 4KB per block
- Total: 4MB disk virtual

---

#### 2. `inode.py` - INode System
**Fungsi utama:**
- Class `INode` untuk metadata file/directory
- Enum `NodeType` (FILE, DIRECTORY)
- File metadata: name, size, timestamps, permissions
- Block pointers untuk file data
- Parent-child relationship untuk directories

**Metadata yang disimpan:**
- `inode_id`: Unique identifier
- `name`: Nama file/directory
- `node_type`: FILE atau DIRECTORY
- `parent_id`: ID parent directory
- `created_at`: Timestamp pembuatan
- `modified_at`: Timestamp modifikasi terakhir
- `size`: Ukuran file dalam bytes
- `blocks`: List of allocated block indices
- `content`: Konten file (simplified)
- `children`: List of child inode IDs (untuk directory)
- `permissions`: rwx permissions

**Konsep OS:**
- INode-based file system (seperti Unix/Linux)
- Metadata separation from data
- Hierarchical structure

---

#### 3. `filesystem.py` - VFS Manager
**Fungsi utama:**
- Class `VirtualFileSystem` sebagai manager utama
- Operasi CRUD lengkap
- Path resolution
- Directory traversal
- Save/load state

**Operasi yang diimplementasikan:**
- `create_directory(path)`: Buat direktori baru
- `create_file(path, content)`: Buat file baru
- `write_file(path, content)`: Update konten file
- `read_file(path)`: Baca konten file
- `delete(path)`: Hapus file/directory
- `list_directory(path)`: List isi directory
- `rename(old_path, new_name)`: Rename file/directory
- `get_tree(path)`: Dapatkan struktur tree
- `get_stats()`: Statistik VFS
- `save_to_file(filepath)`: Simpan state ke JSON
- `load_from_file(filepath)`: Load state dari JSON

**Algoritma penting:**
- Path parsing dan validation
- INode lookup by path (traversal)
- Block allocation untuk file baru
- Space reclamation saat delete

**Konsep OS:**
- Virtual File System layer
- Path resolution
- Directory hierarchy
- File operations

---

### Backend API (api/)

#### 4. `app.py` - Flask REST API
**Fungsi utama:**
- Flask web server
- REST API endpoints
- Request/response handling
- Auto-save VFS state

**Endpoints:**
```
GET  /                      → Serve main HTML page
GET  /api/stats             → Get VFS statistics
GET  /api/tree              → Get directory tree
GET  /api/list?path=/       → List directory contents
POST /api/mkdir             → Create directory
POST /api/create            → Create file
GET  /api/read?path=/file   → Read file content
POST /api/write             → Write/update file
DELETE /api/delete          → Delete file/directory
POST /api/rename            → Rename file/directory
POST /api/reset             → Reset VFS to initial state
```

**Response format:**
```json
{
  "success": true/false,
  "message": "...",
  "data": { ... }
}
```

**Features:**
- CORS enabled (akses dari browser)
- Auto-load VFS state saat startup
- Auto-save setelah setiap operasi
- Error handling

---

### Frontend (templates/ & static/)

#### 5. `index.html` - Main Interface
**Struktur:**
- Header dengan title
- Main grid layout:
  - Left: File Explorer
  - Right top: Disk Usage Panel
  - Right middle: File Preview Panel
  - Right bottom: Directory Tree Panel
- Modals untuk:
  - Create file/directory
  - Edit file
  - Rename

**Komponen UI:**
- Toolbar dengan action buttons
- File list dengan icons dan metadata
- Disk usage bar dengan persentase
- Statistics boxes
- Tree view recursive

---

#### 6. `style.css` - Styling
**Design system:**
- Dark theme dengan CSS variables
- Responsive grid layout
- Modern UI dengan shadows dan transitions
- Custom scrollbar
- Modal animations

**Color scheme:**
- Background: Dark blue (#0f172a)
- Panels: Slate (#1e293b)
- Primary: Blue (#2563eb)
- Danger: Red (#dc2626)
- Success: Green (#16a34a)

**Responsive:**
- Desktop: 2-column grid
- Tablet: Single column
- Mobile: Stacked layout

---

#### 7. `app.js` - Frontend Logic
**Fungsi utama:**
- API communication dengan fetch()
- UI update dan event handling
- Modal management
- Tree rendering recursive

**Global state:**
- `currentPath`: Path direktori saat ini
- `createType`: file atau directory
- `editingPath`: Path file yang sedang diedit
- `renamingPath`: Path yang sedang direname

**Key functions:**
- `loadDirectory(path)`: Load dan display isi directory
- `refreshView()`: Refresh semua panel
- `loadStats()`: Load disk usage statistics
- `loadTree()`: Load directory tree
- `previewFile(path)`: Preview konten file
- `createItem()`: Create file/directory
- `editFile(path)`: Edit file
- `deleteItem(path)`: Delete file/directory
- `showRenameDialog(path)`: Rename dialog

**Auto-refresh:**
- Stats di-refresh setiap 5 detik
- View di-refresh setelah setiap operasi

---

## 🔄 Data Flow

### Create File Flow:
```
User clicks "New File" 
  → showCreateDialog('file')
  → User inputs name & content
  → createItem()
  → API: POST /api/create
  → VFS: create_file()
  → Allocate blocks
  → Save INode
  → Save VFS state
  → Response success
  → refreshView()
  → UI updates
```

### Read File Flow:
```
User clicks "View" on file
  → previewFile(path)
  → API: GET /api/read?path=...
  → VFS: read_file()
  → Return file content
  → Display in preview panel
```

### Delete File Flow:
```
User clicks "Delete"
  → Confirm dialog
  → deleteItem(path)
  → API: DELETE /api/delete
  → VFS: delete()
  → Free allocated blocks
  → Remove from parent
  → Remove INode
  → Save VFS state
  → Response success
  → refreshView()
  → UI updates
```

---

## 💾 Persistensi Data

### Format: `vfs_state.json`
```json
{
  "disk": {
    "total_blocks": 1024,
    "block_size": 4096,
    "block_allocation": [true, false, ...],
    "used_blocks": 15
  },
  "inodes": {
    "1": {
      "inode_id": 1,
      "name": "/",
      "node_type": "directory",
      "parent_id": null,
      "created_at": "2024-10-08T...",
      "modified_at": "2024-10-08T...",
      "size": 0,
      "blocks": [],
      "content": "",
      "children": [2, 3],
      "permissions": "rwx"
    },
    "2": { ... }
  },
  "next_inode_id": 10,
  "root_id": 1
}
```

### Kapan disimpan?
- Setiap kali ada operasi write (create, update, delete, rename)
- Auto-save di backend setelah operasi berhasil

### Kapan di-load?
- Saat server startup
- Otomatis jika file `vfs_state.json` ada

---

## 🧪 Testing

### Unit Test: `test_vfs.py`
Test coverage:
1. ✅ Initialize VFS
2. ✅ Create directory
3. ✅ Create file
4. ✅ List directory
5. ✅ Read file
6. ✅ Write/update file
7. ✅ Rename
8. ✅ Disk usage stats
9. ✅ Directory tree
10. ✅ Save/load state
11. ✅ Delete
12. ✅ Final statistics

**Run test:**
```bash
cd backend
python test_vfs.py
```

---

## 🚀 Quick Start

### Method 1: Batch Script (Recommended)
```bash
run_server.bat
```

### Method 2: PowerShell Script
```powershell
.\run_server.ps1
```

### Method 3: Manual
```bash
cd backend/api
python app.py
```

Akses GUI: `http://localhost:5000`

---

## 📊 Metrics

### Code Statistics:
- **Total Lines of Code**: ~1,700 lines
- **Backend Python**: ~800 lines
- **Frontend JS**: ~400 lines
- **HTML**: ~180 lines
- **CSS**: ~560 lines

### File Count:
- Python files: 5
- HTML files: 1
- CSS files: 1
- JavaScript files: 1
- Documentation: 3
- Scripts: 3

### Features:
- 11 API endpoints
- 15+ file operations
- 3 visualization panels
- Real-time statistics
- Full persistensi

---

## 🎓 Konsep OS yang Didemonstrasikan

1. **Block-level Storage Management**
   - Disk divided into fixed-size blocks
   - Bitmap allocation tracking
   - Free space management

2. **INode File System**
   - Metadata separation from data
   - Unique inode identifiers
   - Block pointers for data location

3. **Directory Hierarchy**
   - Tree-structured directories
   - Parent-child relationships
   - Path resolution algorithm

4. **File Operations**
   - CRUD operations
   - Atomic operations
   - Error handling

5. **Persistensi**
   - State serialization
   - JSON-based storage
   - Recovery from crashes

---

**Project dibuat untuk keperluan UAS - Operating Systems / File Systems**
