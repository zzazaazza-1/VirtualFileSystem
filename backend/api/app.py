"""Flask REST API for PyVFS Web."""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

from flask import Flask, jsonify, request, send_from_directory, session
from flask_cors import CORS
from werkzeug.security import check_password_hash, generate_password_hash

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from vfs import VirtualFileSystem

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / 'data'
USERS_FILE = DATA_DIR / 'users.json'
VFS_STATE_FILE = BASE_DIR / 'vfs_state.json'
USERNAME_RE = re.compile(r'^[A-Za-z0-9_.-]{3,32}$')

app = Flask(
    __name__,
    static_folder='../../frontend/static',
    template_folder='../../frontend/templates',
)
app.secret_key = os.environ.get('PYVFS_SECRET_KEY', 'pyvfs-dev-change-me')
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE='Strict',
)
CORS(app, supports_credentials=True)

DATA_DIR.mkdir(exist_ok=True)
vfs_cache: dict[str, VirtualFileSystem] = {}


def _load_users() -> dict:
    if not USERS_FILE.exists():
        return {}
    with USERS_FILE.open(encoding='utf-8') as f:
        return json.load(f)


def _save_users(users: dict) -> None:
    with USERS_FILE.open('w', encoding='utf-8') as f:
        json.dump(users, f, indent=2)


def _state_file(username: str) -> Path:
    safe = re.sub(r'[^A-Za-z0-9_.-]', '_', username)
    return DATA_DIR / f'vfs_{safe}.json'


def _current_user() -> str | None:
    return session.get('username')


def _get_vfs(username: str | None = None) -> VirtualFileSystem:
    username = username or _current_user()
    if not username:
        raise PermissionError('Login required')
    if username in vfs_cache:
        return vfs_cache[username]

    state_file = _state_file(username)
    if state_file.exists():
        vfs = VirtualFileSystem.load_from_file(str(state_file))
    else:
        vfs = VirtualFileSystem(disk_blocks=1024, block_size=4096)
    vfs_cache[username] = vfs
    return vfs


def save_vfs_state(username: str | None = None) -> None:
    username = username or _current_user()
    if username:
        _get_vfs(username).save_to_file(str(_state_file(username)))


def _json_error(message: str, status: int):
    return jsonify({'success': False, 'message': message}), status


@app.before_request
def require_login():
    if request.path == '/' or request.path.startswith('/static/') or request.path.startswith('/api/auth/'):
        return None
    if request.path.startswith('/api/') and not _current_user():
        return _json_error('Login required', 401)
    return None


@app.route('/')
def index():
    return send_from_directory(app.template_folder, 'index.html')


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json(silent=True) or {}
    username = str(data.get('username', '')).strip()
    password = str(data.get('password', ''))

    if not USERNAME_RE.fullmatch(username):
        return _json_error('Username harus 3-32 karakter: huruf, angka, titik, underscore, atau dash.', 400)
    if len(password) < 4:
        return _json_error('Password minimal 4 karakter.', 400)

    users = _load_users()
    created = False
    if username not in users:
        users[username] = {'password_hash': generate_password_hash(password)}
        _save_users(users)
        created = True
    elif not check_password_hash(users[username]['password_hash'], password):
        return _json_error('Username atau password salah.', 401)

    session.clear()
    session['username'] = username
    _get_vfs(username)
    return jsonify({'success': True, 'data': {'username': username, 'created': created}})


@app.route('/api/auth/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'success': True})


@app.route('/api/auth/me', methods=['GET'])
def me():
    username = _current_user()
    return jsonify({'success': True, 'data': {'username': username} if username else None})


@app.route('/api/stats', methods=['GET'])
def get_stats():
    try:
        return jsonify({'success': True, 'data': _get_vfs().get_stats()})
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/tree', methods=['GET'])
@app.route('/api/fs/tree', methods=['GET'])
def get_tree():
    try:
        path = request.args.get('path', '/')
        return jsonify({'success': True, 'data': _get_vfs().get_tree(path)})
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/list', methods=['GET'])
def list_directory():
    try:
        path = request.args.get('path', '/')
        success, message, entries = _get_vfs().list_directory(path)
        return jsonify({'success': success, 'data': entries, 'message': message}), 200 if success else 404
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/metadata', methods=['GET'])
@app.route('/api/fs/metadata', methods=['GET'])
def get_metadata():
    try:
        path = request.args.get('path') or request.args.get('file_id')
        if not path:
            return _json_error('Path required', 400)
        item_type = request.args.get('type')
        success, message, metadata = _get_vfs().get_metadata(path, item_type)
        return jsonify({'success': success, 'data': metadata, 'message': message}), 200 if success else 404
    except Exception as e:
        return _json_error(str(e), 500)


def _child_path(parent: str, name: str) -> str:
    parent = parent if parent.startswith('/') else f'/{parent}'
    return f'/{name}' if parent == '/' else f'{parent.rstrip("/")}/{name}'


@app.route('/api/mkdir', methods=['POST'])
def create_directory():
    try:
        data = request.get_json(silent=True) or {}
        path = data.get('path') or _child_path(data.get('parent_path', '/'), data.get('name', ''))
        success, message = _get_vfs().create_directory(path)
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/create', methods=['POST'])
def create_file():
    try:
        data = request.get_json(silent=True) or {}
        path = data.get('path') or _child_path(data.get('parent_path', '/'), data.get('name', ''))
        success, message = _get_vfs().create_file(path, data.get('content', ''))
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/fs/create', methods=['POST'])
def fs_create():
    data = request.get_json(silent=True) or {}
    item_type = data.get('type')
    if item_type == 'directory':
        return create_directory()
    if item_type == 'file':
        return create_file()
    return _json_error('type must be file or directory', 400)


@app.route('/api/read', methods=['GET'])
def read_file():
    try:
        path = request.args.get('path')
        if not path:
            return _json_error('Path required', 400)
        success, message, content = _get_vfs().read_file(path)
        return jsonify({'success': success, 'data': {'content': content}, 'message': message}), 200 if success else 404
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/write', methods=['POST'])
def write_file():
    try:
        data = request.get_json(silent=True) or {}
        path = data.get('path')
        if not path:
            return _json_error('Path required', 400)
        success, message = _get_vfs().write_file(path, data.get('content', ''))
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/favorites', methods=['GET'])
def list_favorites():
    try:
        return jsonify({'success': True, 'data': _get_vfs().get_favorites()}), 200
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/favorite/toggle', methods=['POST'])
def toggle_favorite():
    try:
        data = request.get_json(silent=True) or {}
        path = data.get('path')
        if not path:
            return _json_error('Path required', 400)
        success, message, is_fav = _get_vfs().toggle_favorite(path, data.get('type'))
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message, 'data': {'is_favorite': is_fav}}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/delete', methods=['DELETE'])
def delete_path():
    try:
        data = request.get_json(silent=True) or {}
        path = data.get('path')
        if not path:
            return _json_error('Path required', 400)
        success, message = _get_vfs().delete(path, data.get('type'))
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/copy', methods=['POST'])
def copy_item():
    try:
        data = request.get_json(silent=True) or {}
        src = data.get('src_path')
        dest = data.get('dest_path')
        new_name = data.get('new_name')
        if not src or not dest:
            return _json_error('src_path and dest_path required', 400)
        success, message = _get_vfs().copy(src, dest, data.get('type'), new_name=new_name)
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/move', methods=['POST'])
def move_item():
    try:
        data = request.get_json(silent=True) or {}
        src = data.get('src_path')
        dest = data.get('dest_path')
        if not src or not dest:
            return _json_error('src_path and dest_path required', 400)
        success, message = _get_vfs().move(src, dest, data.get('type'))
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/rename', methods=['POST'])
def rename_path():
    try:
        data = request.get_json(silent=True) or {}
        old_path = data.get('old_path')
        new_name = data.get('new_name')
        if not old_path or not new_name:
            return _json_error('old_path and new_name required', 400)
        success, message = _get_vfs().rename(old_path, new_name, data.get('type'))
        if success:
            save_vfs_state()
        return jsonify({'success': success, 'message': message}), 200 if success else 400
    except Exception as e:
        return _json_error(str(e), 500)


@app.route('/api/reset', methods=['POST'])
def reset_vfs():
    try:
        username = _current_user()
        if not username:
            return _json_error('Login required', 401)
        vfs_cache[username] = VirtualFileSystem(disk_blocks=1024, block_size=4096)
        save_vfs_state(username)
        return jsonify({'success': True, 'message': 'VFS reset successfully'})
    except Exception as e:
        return _json_error(str(e), 500)


if __name__ == '__main__':
    print('Starting PyVFS Web Server...')
    if VFS_STATE_FILE.exists():
        print('Legacy vfs_state.json found; new per-user states are stored in backend/api/data/.')
    print('Server running at http://localhost:5000')
    app.run(debug=True, host='0.0.0.0', port=5000)
