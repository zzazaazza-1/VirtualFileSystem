const API_URL = '/api';
const folderSvg = '<svg class="row-icon folder" viewBox="0 0 24 24" aria-hidden="true"><path d="M3 7h7l2 2h9v9.5A1.5 1.5 0 0 1 19.5 20h-15A1.5 1.5 0 0 1 3 18.5z"/></svg>';
const fileSvg = '<svg class="row-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M7 3h7l4 4v14H7zM14 3v5h5"/></svg>';
const bigFolderSvg = '<svg class="big-folder" viewBox="0 0 96 72" aria-hidden="true"><path fill="currentColor" d="M6 18a8 8 0 0 1 8-8h22l8 10h38a8 8 0 0 1 8 8v28a8 8 0 0 1-8 8H14a8 8 0 0 1-8-8z"/><path fill="#f6b800" d="M6 26h84v30a8 8 0 0 1-8 8H14a8 8 0 0 1-8-8z"/></svg>';
const bigFileSvg = '<svg class="file-card-icon" viewBox="0 0 64 64" aria-hidden="true"><path d="M18 6h22l8 8v44H18zM40 6v10h10" fill="currentColor" stroke="currentColor"/></svg>';
const actionSvg = {
    inspect: '<svg viewBox="0 0 24 24"><path d="M11 19a8 8 0 1 1 5.7-2.3L21 21"/></svg>',
    star: '<svg viewBox="0 0 24 24"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>',
    star_filled: '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/></svg>',
    edit: '<svg viewBox="0 0 24 24"><path d="M4 20h4L19 9l-4-4L4 16zM13 7l4 4"/></svg>',
    rename: '<svg viewBox="0 0 24 24"><path d="M4 7h9l7 7-6 6-10-10zM8 8h.01"/></svg>',
    copy: '<svg viewBox="0 0 24 24"><path d="M8 4H6a2 2 0 00-2 2v12a2 2 0 002 2h8a2 2 0 002-2v-2M16 4h2a2 2 0 012 2v6a2 2 0 01-2 2h-8a2 2 0 01-2-2V6a2 2 0 012-2"/></svg>',
    move: '<svg viewBox="0 0 24 24"><path d="M5 12h14M12 5l7 7-7 7"/></svg>',
    delete: '<svg viewBox="0 0 24 24"><path d="M4 7h16M10 11v6M14 11v6M6 7l1 14h10l1-14M9 7V4h6v3"/></svg>',
};

let currentPath = '/';
let filesCache = [];
let createType = 'file';
let editingPath = '';
let renamingPath = '';
let renamingType = '';
let viewMode = 'files'; // files | favorites
let clipboard = null; // { path, type, name }
let activeMenuItem = null;

const $ = id => document.getElementById(id);

document.addEventListener('DOMContentLoaded', async () => {
    bindForms();
    bindActionMenu();
    const me = await apiCall('/auth/me');
    if (me.success && me.data) showApp(me.data.username);
    else showLogin();
});

function bindForms() {
    $('loginForm').addEventListener('submit', login);
    $('createForm').addEventListener('submit', e => { e.preventDefault(); createItem(); });
    $('editForm').addEventListener('submit', e => { e.preventDefault(); saveFile(); });
    $('renameForm').addEventListener('submit', e => { e.preventDefault(); confirmRename(); });
    $('togglePassword').addEventListener('click', () => {
        const input = $('password');
        input.type = input.type === 'password' ? 'text' : 'password';
        $('togglePassword').textContent = input.type === 'password' ? 'Show' : 'Hide';
    });
}

async function apiCall(endpoint, method = 'GET', data = null) {
    try {
        const options = { method, headers: { 'Content-Type': 'application/json' }, credentials: 'same-origin' };
        if (data) options.body = JSON.stringify(data);
        const res = await fetch(`${API_URL}${endpoint}`, options);
        if (res.status === 401 && !endpoint.startsWith('/auth/')) showLogin();
        return await res.json();
    } catch (error) {
        return { success: false, message: error.message };
    }
}

async function login(event) {
    event.preventDefault();
    clearErrors('login');
    const username = $('username').value.trim();
    const password = $('password').value;
    if (username.length < 3) return setErr('usernameError', 'Username minimal 3 karakter.');
    if (password.length < 4) return setErr('passwordError', 'Password minimal 4 karakter.');

    $('loginButton').disabled = true;
    const res = await apiCall('/auth/login', 'POST', { username, password });
    $('loginButton').disabled = false;
    if (res.success) showApp(res.data.username);
    else showSummary('loginError', res.message || 'Login gagal.');
}

function showLogin() {
    $('appView').hidden = true;
    $('loginView').hidden = false;
}

function showApp(username) {
    $('loginView').hidden = true;
    $('appView').hidden = false;
    $('uName').textContent = username;
    $('welcomeName').textContent = username;
    $('uAvatar').textContent = username.slice(0, 1).toUpperCase();
    refreshView();
}

async function logout() {
    await apiCall('/auth/logout', 'POST');
    showLogin();
}

async function refreshView() {
    if (viewMode === 'favorites') return Promise.all([loadFavorites(), loadStats()]);
    await Promise.all([loadDirectory(currentPath), loadStats()]);
}

async function loadDirectory(path = '/') {
    viewMode = 'files';
    currentPath = path;
    renderBreadcrumbs();
    closeInspector();
    $('tbody').innerHTML = '<tr><td colspan="5" class="empty-row">Loading...</td></tr>';

    const res = await apiCall(`/list?path=${encodeURIComponent(path)}`);
    if (!res.success) {
        $('tbody').innerHTML = `<tr><td colspan="5" class="empty-row">${escapeHtml(res.message || 'Gagal memuat folder.')}</td></tr>`;
        return;
    }

    filesCache = res.data.sort((a, b) => a.type === b.type ? a.name.localeCompare(b.name) : (a.type === 'directory' ? -1 : 1));
    renderFiles(filesCache);
}

async function loadFavorites() {
    viewMode = 'favorites';
    $('breadcrumbs').innerHTML = '<button>Favorites</button>';
    closeInspector();
    $('tbody').innerHTML = '<tr><td colspan="5" class="empty-row">Loading...</td></tr>';

    const res = await apiCall('/favorites');
    if (!res.success) {
        $('tbody').innerHTML = `<tr><td colspan="5" class="empty-row">${escapeHtml(res.message || 'Gagal memuat favorites.')}</td></tr>`;
        return;
    }
    filesCache = res.data;
    renderFiles(filesCache);
}

function renderFiles(files) {
    $('itemBadge').textContent = `${files.length} item`;
    renderFolderChips(files);
    renderQuickGrid(files);
    renderSideFolders(files);

    if (!files.length) {
        $('tbody').innerHTML = '<tr><td colspan="5" class="empty-row">Folder kosong. Buat folder atau file baru.</td></tr>';
        return;
    }

    $('tbody').innerHTML = files.map(file => {
        const path = escapeAttr(file.path);
        const isDir = file.type === 'directory';
        const fileJson = encodeURIComponent(JSON.stringify({
            name: file.name,
            path: file.path,
            type: file.type,
            is_favorite: !!file.is_favorite
        }));

        return `<tr>
            <td><div class="name-cell">${isDir ? folderSvg : fileSvg}<button onclick="openItem('${path}','${file.type}')">${escapeHtml(file.name)}</button></div></td>
            <td><span class="type-pill ${isDir ? '' : 'file'}">${isDir ? 'Folder' : 'File'}</span></td>
            <td>${isDir ? '-' : formatBytes(file.size)}</td>
            <td>${new Date(file.modified_at).toLocaleDateString('id-ID')}</td>
            <td class="right">
                <button class="kebab-btn" title="Opsi" aria-label="Opsi ${escapeAttr(file.name)}" onclick="openActionMenu(event, '${fileJson}')">⋮</button>
            </td>
        </tr>`;
    }).join('');
}

function renderFolderChips(files) {
    if (viewMode === 'favorites') {
        $('folderChips').innerHTML = '';
        return;
    }
    const dirs = files.filter(f => f.type === 'directory').slice(0, 8);
    $('folderChips').innerHTML = dirs.length ? dirs.map(dir => {
        const dirJson = encodeURIComponent(JSON.stringify({
            name: dir.name,
            path: dir.path,
            type: dir.type,
            is_favorite: !!dir.is_favorite
        }));
        return `
            <button class="chip" onclick="loadDirectory('${escapeAttr(dir.path)}')">
                ${folderSvg}<span>${escapeHtml(dir.name)}</span>
                <span class="kebab" title="Opsi" onclick="event.stopPropagation(); openActionMenu(event, '${dirJson}')">⋮</span>
            </button>`;
    }).join('') : '<p class="empty-note">Belum ada folder.</p>';
}

function renderQuickGrid(files) {
    if (viewMode === 'favorites') {
        $('quickGrid').innerHTML = '';
        return;
    }
    const items = files.slice(0, 4);
    $('quickGrid').innerHTML = items.length ? items.map(item => `
        <button class="quick-card" onclick="openItem('${escapeAttr(item.path)}','${item.type}')">
            ${item.type === 'directory' ? bigFolderSvg : bigFileSvg}
            <strong>${escapeHtml(item.name)}</strong>
            <small>${item.type === 'directory' ? 'Folder' : formatBytes(item.size)}</small>
        </button>`).join('') : '<p class="empty-note">Belum ada aktivitas.</p>';
}

function renderSideFolders(files) {
    if (viewMode === 'favorites') return;
    const dirs = files.filter(f => f.type === 'directory').slice(0, 5);
    $('sideFolders').innerHTML = dirs.length ? dirs.map(dir => `
        <button class="folder-link" onclick="loadDirectory('${escapeAttr(dir.path)}')">${folderSvg}<span>${escapeHtml(dir.name)}</span></button>`).join('') : '<p class="empty-note">Kosong</p>';
}

function filterFiles(query) {
    const q = query.trim().toLowerCase();
    renderFiles(q ? filesCache.filter(file => file.name.toLowerCase().includes(q)) : filesCache);
}

function openItem(path, type) {
    if (type === 'directory') loadDirectory(path);
    else inspectItem(path, type);
}

async function inspectItem(path, type = '') {
    const suffix = type ? `&type=${encodeURIComponent(type)}` : '';
    const res = await apiCall(`/metadata?path=${encodeURIComponent(path)}${suffix}`);
    if (!res.success) return alert(res.message || 'Metadata gagal dimuat.');

    const meta = res.data;
    let preview = '';
    let isBase64 = false;
    let base64Link = '';

    if (meta.type === 'file') {
        const read = await apiCall(`/read?path=${encodeURIComponent(path)}`);
        if (read.success) {
            const content = read.data.content;
            if (content.startsWith('data:')) {
                isBase64 = true;
                if (content.startsWith('data:image/')) {
                    preview = `<img src="${content}" style="max-width:100%; max-height:200px; border-radius:6px; margin-top:8px;" alt="preview">`;
                } else if (content.startsWith('data:text/') || content.startsWith('data:application/json') || content.includes(';base64') === false) {
                    try {
                        const decodedText = await (await fetch(content)).text();
                        preview = `<pre class="preview-box">${escapeHtml(decodedText)}</pre>`;
                    } catch(e) {
                        preview = `<a href="${content}" download="${meta.name}" class="btn btn-outline" style="margin-top:8px">⬇️ Download File</a>`;
                    }
                } else {
                    preview = `<a href="${content}" download="${meta.name}" class="btn btn-outline" style="margin-top:8px">⬇️ Download File</a>`;
                }
            } else {
                preview = `<pre class="preview-box">${escapeHtml(content || '(File kosong)')}</pre>`;
            }
        }
    }

    $('inspBody').innerHTML = `<div class="metadata-body">
        ${metaRow('Path', meta.path)}
        ${metaRow('Tipe', meta.type)}
        ${metaRow('Ukuran', formatBytes(meta.size))}
        ${metaRow('INode ID', meta.inode_id)}
        ${metaRow('Blok Disk', meta.blocks.length ? meta.blocks.join(', ') : '-')}
        ${metaRow('Dibuat', new Date(meta.created_at).toLocaleString('id-ID'))}
        ${metaRow('Diubah', new Date(meta.modified_at).toLocaleString('id-ID'))}
        ${metaRow('Favorite', meta.is_favorite ? 'Ya' : 'Tidak')}
        ${meta.type === 'file' ? (isBase64 ? preview : preview) : ''}
    </div>`;
    $('inspector').hidden = false;
}

function metaRow(label, value) {
    return `<div class="meta-row"><span>${label}</span><strong>${escapeHtml(String(value))}</strong></div>`;
}

function closeInspector() {
    $('inspector').hidden = true;
}

async function loadStats() {
    const res = await apiCall('/stats');
    if (!res.success) return;
    const { disk, total_files, total_directories } = res.data;
    $('cFilesSide').textContent = total_files;
    $('cDirsSide').textContent = total_directories;
    $('sUsed').textContent = formatBytes(disk.used_size);
    $('sUsed2').textContent = formatBytes(disk.used_size);
    $('sTotal').textContent = formatBytes(disk.total_size);
    $('diskBar').style.width = `${disk.usage_percent}%`;
}

function renderBreadcrumbs() {
    const parts = currentPath.split('/').filter(Boolean);
    let path = '';
    let html = '<button onclick="loadDirectory(\'/\')">All Files</button>';
    
    if (viewMode === 'favorites') {
        html = '<button onclick="loadFavorites()">Favorites</button>';
    } else {
        for (const part of parts) {
            path += `/${part}`;
            html += ` / <button onclick="loadDirectory('${escapeAttr(path)}')">${escapeHtml(part)}</button>`;
        }
    }
    
    $('breadcrumbs').innerHTML = html;
}

async function toggleFavorite(path, type) {
    const res = await apiCall('/favorite/toggle', 'POST', { path, type });
    if (res.success) refreshView();
    else alert(res.message);
}

function showCreateDialog(type) {
    createType = type;
    clearErrors('create');
    $('createDialogTitle').textContent = type === 'directory' ? 'Buat Folder' : 'Buat File';
    $('contentGroup').hidden = type !== 'file';
    $('newItemName').value = '';
    $('newFileContent').value = '';
    $('uploadInput').value = '';
    $('createPath').textContent = currentPath;
    $('createDialog').showModal();
    $('newItemName').focus();
}

function closeCreateDialog() { $('createDialog').close(); }

async function createItem() {
    clearErrors('create');
    const name = $('newItemName').value.trim();
    const error = validateName(name);
    if (error) return setErr('newItemNameError', error);

    const fileInput = $('uploadInput').files[0];
    const payload = { parent_path: currentPath, name };

    if (createType === 'directory') {
        const res = await apiCall('/mkdir', 'POST', payload);
        if (res.success) { closeCreateDialog(); refreshView(); }
        else showSummary('createError', res.message || 'Gagal menyimpan.');
    } else {
        let content = $('newFileContent').value;
        if (fileInput) {
            const reader = new FileReader();
            reader.onload = async (e) => {
                payload.content = e.target.result; // Base64 data URL
                const res = await apiCall('/create', 'POST', payload);
                if (res.success) { closeCreateDialog(); refreshView(); }
                else showSummary('createError', res.message || 'Gagal menyimpan.');
            };
            reader.readAsDataURL(fileInput);
            return;
        }
        
        payload.content = content;
        const res = await apiCall('/create', 'POST', payload);
        if (res.success) { closeCreateDialog(); refreshView(); }
        else showSummary('createError', res.message || 'Gagal menyimpan.');
    }
}

async function editFile(path) {
    editingPath = path;
    const res = await apiCall(`/read?path=${encodeURIComponent(path)}`);
    if (!res.success) return alert(res.message || 'Gagal membaca file.');
    $('editFileName').textContent = path.split('/').pop();
    $('editFileContent').value = res.data.content;
    $('editDialog').showModal();
}

function closeEditDialog() { $('editDialog').close(); }

async function saveFile() {
    const res = await apiCall('/write', 'POST', { path: editingPath, content: $('editFileContent').value });
    if (res.success) { closeEditDialog(); await refreshView(); inspectItem(editingPath, 'file'); }
    else alert(res.message || 'Gagal menyimpan file.');
}

function showRenameDialog(path, type = '') {
    renamingPath = path;
    renamingType = type;
    clearErrors('rename');
    $('renameInput').value = path.split('/').pop();
    $('renameDialog').showModal();
    $('renameInput').focus();
}

function closeRenameDialog() { $('renameDialog').close(); }

async function confirmRename() {
    clearErrors('rename');
    const new_name = $('renameInput').value.trim();
    const error = validateName(new_name);
    if (error) return setErr('renameInputError', error);
    const res = await apiCall('/rename', 'POST', { old_path: renamingPath, new_name, type: renamingType });
    if (res.success) { closeRenameDialog(); refreshView(); }
    else showSummary('renameError', res.message || 'Rename gagal.');
}

async function deleteItem(path, type) {
    if (!confirm(`Hapus ${type === 'directory' ? 'folder beserta isinya' : 'file'}?\n\n${path}`)) return;
    const res = await apiCall('/delete', 'DELETE', { path, type });
    if (res.success) refreshView();
    else alert(res.message || 'Hapus gagal.');
}

async function resetDisk() {
    if (!confirm('Reset virtual disk? Semua data user ini akan hilang.')) return;
    const res = await apiCall('/reset', 'POST');
    if (res.success) { currentPath = '/'; refreshView(); }
    else alert(res.message || 'Reset gagal.');
}

let moveAction = 'copy'; // copy | move
let moveSourcePath = '';
let moveSourceType = '';

async function showMoveDialog(path, type, action) {
    moveAction = action;
    moveSourcePath = path;
    moveSourceType = type;
    $('moveDialogTitle').textContent = action === 'copy' ? 'Copy ke folder' : 'Pindahkan ke folder';
    $('moveSubmitBtn').textContent = action === 'copy' ? 'Copy' : 'Pindah';
    $('moveItemName').textContent = path;
    $('moveDestPath').value = currentPath;
    clearErrors('move');

    // Load all folders for quick pick
    const tree = await apiCall('/tree');
    const folders = [];
    function walkTree(node, indent = 0) {
        if (!node || !node.path || node.type !== 'directory') return;
        // Jangan tampilkan folder sumber itu sendiri atau anak-anaknya
        if (type === 'directory') {
            if (node.path === path || node.path.startsWith(path + '/')) return;
        }
        const isRoot = node.path === '/';
        const indentStr = isRoot ? '' : '— '.repeat(indent);
        const displayName = isRoot ? '📁 / (Root)' : `${indentStr}📁 ${node.name}`;
        folders.push({ path: node.path, name: displayName });
        if (node.children) {
            node.children.forEach(c => {
                if (c && c.type === 'directory') {
                    walkTree(c, isRoot ? 1 : indent + 1);
                }
            });
        }
    }
    if (tree.success !== false) walkTree(tree.data || tree);
    $('moveFolderList').innerHTML = folders.length ? folders.map(f =>
        `<button type="button" class="folder-pick" onclick="document.getElementById('moveDestPath').value='${escapeAttr(f.path)}'">${escapeHtml(f.name)}</button>`
    ).join('') : '<p class="empty-note" style="padding:8px;font-size:11px;color:var(--muted)">Tidak ada folder tujuan lain.</p>';

    $('moveDialog').showModal();
}

function closeMoveDialog() { $('moveDialog').close(); }

/* Clipboard & Context Action Menu */
function copyToClipboard(path, type, name) {
    clipboard = { path, type, name };
    updatePasteButton();
    closeActionMenu();
}

function clearClipboard() {
    clipboard = null;
    updatePasteButton();
}

function updatePasteButton() {
    const btn = $('pasteBtn');
    if (!btn) return;
    if (clipboard) {
        btn.style.display = 'inline-flex';
        $('pasteItemName').textContent = clipboard.name;
    } else {
        btn.style.display = 'none';
    }
}

async function pasteClipboard() {
    if (!clipboard) return;
    const res = await apiCall('/copy', 'POST', {
        src_path: clipboard.path,
        dest_path: currentPath,
        type: clipboard.type
    });
    if (res.success) {
        refreshView();
    } else {
        alert(res.message || 'Gagal paste item.');
    }
}

function openActionMenu(event, encodedFile) {
    event.stopPropagation();
    const file = JSON.parse(decodeURIComponent(encodedFile));
    activeMenuItem = file;

    const menu = $('actionMenu');
    const btn = event.currentTarget;
    const rect = btn.getBoundingClientRect();

    $('actFavText').textContent = file.is_favorite ? 'Hapus Favorite' : 'Tambah Favorite';
    $('actEdit').style.display = file.type === 'file' ? 'flex' : 'none';

    menu.hidden = false;
    const menuWidth = 165;
    let left = rect.right - menuWidth;
    if (left < 10) left = 10;
    let top = rect.bottom + 4;
    if (top + 260 > window.innerHeight) {
        top = Math.max(10, rect.top - 260);
    }
    menu.style.left = `${left}px`;
    menu.style.top = `${top}px`;
}

function closeActionMenu() {
    const menu = $('actionMenu');
    if (menu) menu.hidden = true;
    activeMenuItem = null;
}

function bindActionMenu() {
    $('actFav').onclick = () => {
        if (!activeMenuItem) return;
        toggleFavorite(activeMenuItem.path, activeMenuItem.type);
        closeActionMenu();
    };
    $('actInspect').onclick = () => {
        if (!activeMenuItem) return;
        inspectItem(activeMenuItem.path, activeMenuItem.type);
        closeActionMenu();
    };
    $('actEdit').onclick = () => {
        if (!activeMenuItem) return;
        editFile(activeMenuItem.path);
        closeActionMenu();
    };
    $('actCopy').onclick = () => {
        if (!activeMenuItem) return;
        copyToClipboard(activeMenuItem.path, activeMenuItem.type, activeMenuItem.name);
    };
    $('actMove').onclick = () => {
        if (!activeMenuItem) return;
        const item = activeMenuItem;
        closeActionMenu();
        showMoveDialog(item.path, item.type, 'move');
    };
    $('actRename').onclick = () => {
        if (!activeMenuItem) return;
        const item = activeMenuItem;
        closeActionMenu();
        showRenameDialog(item.path, item.type);
    };
    $('actDelete').onclick = () => {
        if (!activeMenuItem) return;
        const item = activeMenuItem;
        closeActionMenu();
        deleteItem(item.path, item.type);
    };

    document.addEventListener('click', (e) => {
        if (!e.target.closest('#actionMenu')) closeActionMenu();
    });
    window.addEventListener('resize', closeActionMenu);
    window.addEventListener('scroll', closeActionMenu, true);
}

$('moveForm')?.addEventListener('submit', async (e) => {
    e.preventDefault();
    clearErrors('move');
    const dest = $('moveDestPath').value.trim();
    if (!dest) return setErr('moveError', 'Pilih folder tujuan');

    const endpoint = moveAction === 'copy' ? '/copy' : '/move';
    const res = await apiCall(endpoint, 'POST', { src_path: moveSourcePath, dest_path: dest, type: moveSourceType });
    if (res.success) { closeMoveDialog(); refreshView(); }
    else showSummary('moveError', res.message || 'Gagal.');
});

function validateName(name) {
    if (!name || name === '.' || name === '..') return 'Nama tidak valid.';
    if (name.includes('/') || name.includes('\\')) return 'Nama tidak boleh memakai slash.';
    if (/\p{Cc}/u.test(name)) return 'Nama mengandung karakter ilegal.';
    return '';
}

function formatBytes(bytes) {
    if (!bytes) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB'];
    const index = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
    const value = bytes / Math.pow(1024, index);
    return `${value.toFixed(value >= 10 || index === 0 ? 0 : 1)} ${units[index]}`;
}

function escapeHtml(value) {
    const div = document.createElement('div');
    div.textContent = value;
    return div.innerHTML;
}

function escapeAttr(value) {
    return escapeHtml(value).replaceAll("'", '&#39;');
}

function setErr(id, message) { $(id).textContent = message; }
function showSummary(id, message) { const el = $(id); el.textContent = message; el.hidden = false; el.focus(); }
function clearErrors(scope) {
    const ids = scope === 'login' ? ['loginError', 'usernameError', 'passwordError'] : scope === 'create' ? ['createError', 'newItemNameError'] : scope === 'move' ? ['moveError'] : ['renameError', 'renameInputError'];
    ids.forEach(id => { const el = $(id); if (!el) return; el.textContent = ''; if (el.classList.contains('alert')) el.hidden = true; });
}
