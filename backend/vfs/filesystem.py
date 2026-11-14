"""
Virtual File System - Core manager
"""
import json
import math
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path as PathLib

from .disk import VirtualDisk
from .inode import INode, NodeType


class VirtualFileSystem:
    """Main VFS manager"""
    
    def __init__(self, disk_blocks: int = 1024, block_size: int = 4096):
        """Initialize VFS with a virtual disk"""
        self.disk = VirtualDisk(disk_blocks, block_size)
        self.inodes: Dict[int, INode] = {}
        self.next_inode_id = 1
        
        # Create root directory
        self.root = self._create_inode("/", NodeType.DIRECTORY, parent_id=None)
        
    def _create_inode(self, name: str, node_type: NodeType, parent_id: Optional[int] = None) -> INode:
        """Create a new INode"""
        inode = INode(name, node_type, parent_id, self.next_inode_id)
        self.inodes[self.next_inode_id] = inode
        self.next_inode_id += 1
        
        # Add to parent's children if has parent
        if parent_id is not None and parent_id in self.inodes:
            self.inodes[parent_id].add_child(inode.inode_id)
            
        return inode
        
    def _parse_path(self, path: str) -> List[str]:
        """Parse path string into safe components."""
        path = (path or "").strip().replace('\\', '/')
        parts = [p for p in path.split('/') if p]
        if any(p in {'.', '..'} for p in parts):
            raise ValueError("Path traversal is not allowed")
        return parts

    def _validate_name(self, name: str) -> Tuple[bool, str]:
        """Validate one file/folder name at the API trust boundary."""
        if not name or name in {'.', '..'}:
            return False, "Nama file tidak boleh kosong, menggunakan . atau .."
        if '/' in name or '\\' in name or any(ord(ch) < 32 for ch in name):
            return False, "Nama file mengandung karakter ilegal"
        return True, ""
        
    def _coerce_node_type(self, node_type: Any) -> Optional[NodeType]:
        if isinstance(node_type, NodeType):
            return node_type
        if isinstance(node_type, str):
            try:
                return NodeType(node_type)
            except ValueError:
                return None
        return None

    def _find_inode_by_path(self, path: str, node_type: Any = None) -> Optional[INode]:
        """Find INode by path. Final segment may be type-qualified."""
        expected_type = self._coerce_node_type(node_type)
        if path == '/':
            return self.root if expected_type in {None, NodeType.DIRECTORY} else None
            
        parts = self._parse_path(path)
        current = self.root
        
        for index, part in enumerate(parts):
            is_last = index == len(parts) - 1
            found = False
            for child_id in current.children:
                child = self.inodes[child_id]
                if child.name != part:
                    continue
                if is_last:
                    if expected_type is not None and child.node_type != expected_type:
                        continue
                elif child.node_type != NodeType.DIRECTORY:
                    continue
                current = child
                found = True
                break
            if not found:
                return None
                
        return current
        
    def _get_full_path(self, inode: INode) -> str:
        """Get full path of an INode"""
        if inode.inode_id == self.root.inode_id:
            return "/"
            
        parts = []
        current = inode
        
        while current.parent_id is not None:
            parts.append(current.name)
            current = self.inodes[current.parent_id]
            
        parts.reverse()
        return "/" + "/".join(parts)
        
    def create_directory(self, path: str) -> Tuple[bool, str]:
        """
        Create a new directory
        
        Args:
            path: Full path of directory to create
            
        Returns:
            Tuple of (success, message)
        """
        try:
            parts = self._parse_path(path)
        except ValueError as e:
            return False, str(e)
        if not parts:
            return False, "Invalid path"
            
        # Find parent directory
        parent_path = "/" + "/".join(parts[:-1]) if len(parts) > 1 else "/"
        parent = self._find_inode_by_path(parent_path, NodeType.DIRECTORY)
        
        if not parent:
            return False, f"Parent directory not found: {parent_path}"
            
        if parent.node_type != NodeType.DIRECTORY:
            return False, f"Parent is not a directory: {parent_path}"
            
        # Check if already exists
        dir_name = parts[-1]
        for child_id in parent.children:
            child = self.inodes[child_id]
            if child.name == dir_name and child.node_type == NodeType.DIRECTORY:
                return False, f"Folder sudah ada: {dir_name}"
                
        valid, error = self._validate_name(dir_name)
        if not valid:
            return False, error

        # Create directory
        self._create_inode(dir_name, NodeType.DIRECTORY, parent.inode_id)
        return True, f"Directory created: {path}"
        
    def create_file(self, path: str, content: str = "") -> Tuple[bool, str]:
        """
        Create a new file
        
        Args:
            path: Full path of file to create
            content: File content
            
        Returns:
            Tuple of (success, message)
        """
        try:
            parts = self._parse_path(path)
        except ValueError as e:
            return False, str(e)
        if not parts:
            return False, "Invalid path"
            
        # Find parent directory
        parent_path = "/" + "/".join(parts[:-1]) if len(parts) > 1 else "/"
        parent = self._find_inode_by_path(parent_path, NodeType.DIRECTORY)
        
        if not parent:
            return False, f"Parent directory not found: {parent_path}"
            
        if parent.node_type != NodeType.DIRECTORY:
            return False, f"Parent is not a directory: {parent_path}"
            
        # Check if already exists
        file_name = parts[-1]
        valid, error = self._validate_name(file_name)
        if not valid:
            return False, error
        for child_id in parent.children:
            child = self.inodes[child_id]
            if child.name == file_name and child.node_type == NodeType.FILE:
                return False, f"File sudah ada: {file_name}"
                
        # Calculate blocks needed
        content_size = len(content.encode('utf-8'))
        blocks_needed = math.ceil(content_size / self.disk.block_size) if content_size > 0 else 1
        
        # Allocate blocks
        allocated_blocks = self.disk.allocate_blocks(blocks_needed)
        if allocated_blocks is None:
            return False, "Not enough disk space"
            
        # Create file
        file_node = self._create_inode(file_name, NodeType.FILE, parent.inode_id)
        file_node.content = content
        file_node.blocks = allocated_blocks
        file_node.update_size(content_size)
        
        return True, f"File created: {path}"
        
    def write_file(self, path: str, content: str) -> Tuple[bool, str]:
        """Write content to existing file"""
        try:
            file_node = self._find_inode_by_path(path, NodeType.FILE)
        except ValueError as e:
            return False, str(e)
        
        if not file_node:
            return False, f"File not found: {path}"
            
        if file_node.node_type != NodeType.FILE:
            return False, f"Not a file: {path}"
            
        # Calculate new blocks needed
        content_size = len(content.encode('utf-8'))
        blocks_needed = math.ceil(content_size / self.disk.block_size) if content_size > 0 else 1
        
        # Free old blocks
        if file_node.blocks:
            self.disk.free_blocks(file_node.blocks)
            
        # Allocate new blocks
        allocated_blocks = self.disk.allocate_blocks(blocks_needed)
        if allocated_blocks is None:
            return False, "Not enough disk space"
            
        file_node.content = content
        file_node.blocks = allocated_blocks
        file_node.update_size(content_size)
        
        return True, f"File updated: {path}"
        
    def read_file(self, path: str) -> Tuple[bool, str, str]:
        """
        Read file content
        
        Returns:
            Tuple of (success, message, content)
        """
        try:
            file_node = self._find_inode_by_path(path, NodeType.FILE)
        except ValueError as e:
            return False, str(e), ""
        
        if not file_node:
            return False, f"File not found: {path}", ""
            
        if file_node.node_type != NodeType.FILE:
            return False, f"Not a file: {path}", ""
            
        return True, "Success", file_node.content
        
    def _delete_inode_recursive(self, node: INode):
        """Delete node and all children, freeing file blocks."""
        for child_id in list(node.children):
            self._delete_inode_recursive(self.inodes[child_id])

        if node.node_type == NodeType.FILE and node.blocks:
            self.disk.free_blocks(node.blocks)

        if node.parent_id:
            self.inodes[node.parent_id].remove_child(node.inode_id)

        del self.inodes[node.inode_id]

    def delete(self, path: str, node_type: Any = None) -> Tuple[bool, str]:
        """Delete file or directory recursively."""
        if path == '/':
            return False, "Cannot delete root directory"
            
        try:
            node = self._find_inode_by_path(path, node_type)
        except ValueError as e:
            return False, str(e)
        if not node:
            return False, f"Path not found: {path}"

        self._delete_inode_recursive(node)
        return True, f"Deleted: {path}"
        
    def get_metadata(self, path: str, node_type: Any = None) -> Tuple[bool, str, Dict[str, Any]]:
        """Get metadata for a file or directory."""
        try:
            node = self._find_inode_by_path(path, node_type)
        except ValueError as e:
            return False, str(e), {}
        if not node:
            return False, f"Path not found: {path}", {}
        return True, "Success", {
            'inode_id': node.inode_id,
            'name': node.name,
            'type': node.node_type.value,
            'size': node.size,
            'created_at': node.created_at.isoformat(),
            'modified_at': node.modified_at.isoformat(),
            'path': self._get_full_path(node),
            'permissions': node.permissions,
            'blocks': node.blocks,
            'children_count': len(node.children),
            'is_favorite': node.is_favorite,
        }

    def list_directory(self, path: str) -> Tuple[bool, str, List[Dict[str, Any]]]:
        """
        List directory contents
        
        Returns:
            Tuple of (success, message, list of entries)
        """
        try:
            dir_node = self._find_inode_by_path(path, NodeType.DIRECTORY)
        except ValueError as e:
            return False, str(e), []
        
        if not dir_node:
            return False, f"Directory not found: {path}", []
            
        if dir_node.node_type != NodeType.DIRECTORY:
            return False, f"Not a directory: {path}", []
            
        entries = []
        for child_id in dir_node.children:
            child = self.inodes[child_id]
            entries.append({
                'name': child.name,
                'type': child.node_type.value,
                'size': child.size,
                'created_at': child.created_at.isoformat(),
                'modified_at': child.modified_at.isoformat(),
                'path': self._get_full_path(child),
                'permissions': child.permissions,
                'is_favorite': child.is_favorite
            })
            
        return True, "Success", entries
        
    def _build_tree_node(self, node: INode) -> Dict[str, Any]:
        return {
            'name': node.name,
            'type': node.node_type.value,
            'path': self._get_full_path(node),
            'size': node.size,
            'children': [self._build_tree_node(self.inodes[cid]) for cid in node.children] if node.node_type == NodeType.DIRECTORY else []
        }

    def get_tree(self, path: str = "/") -> Dict[str, Any]:
        """Get directory tree structure"""
        try:
            node = self._find_inode_by_path(path)
        except ValueError:
            return {}
        if not node:
            return {}
        return self._build_tree_node(node)
        
    def get_favorites(self) -> List[Dict[str, Any]]:
        """Get all favorite files and directories."""
        entries = []
        for node in self.inodes.values():
            if node.is_favorite and node.inode_id != self.root.inode_id:
                entries.append({
                    'name': node.name,
                    'type': node.node_type.value,
                    'size': node.size,
                    'created_at': node.created_at.isoformat(),
                    'modified_at': node.modified_at.isoformat(),
                    'path': self._get_full_path(node),
                    'permissions': node.permissions,
                    'is_favorite': node.is_favorite
                })
        return sorted(entries, key=lambda x: (x['type'] != 'directory', x['name']))

    def toggle_favorite(self, path: str, node_type: Any = None) -> Tuple[bool, str, bool]:
        """Toggle favorite status."""
        if path == '/':
            return False, "Cannot favorite root directory", False
        try:
            node = self._find_inode_by_path(path, node_type)
        except ValueError as e:
            return False, str(e), False
        if not node:
            return False, f"Path not found: {path}", False
            
        node.is_favorite = not node.is_favorite
        return True, "Success", node.is_favorite

    def _generate_copy_name(self, dest_parent: INode, original_name: str, node_type: NodeType) -> str:
        existing = {self.inodes[cid].name for cid in dest_parent.children if self.inodes[cid].node_type == node_type}
        if original_name not in existing:
            return original_name

        if node_type == NodeType.FILE and '.' in original_name and not original_name.startswith('.'):
            base, ext = original_name.rsplit('.', 1)
            ext = f".{ext}"
        else:
            base, ext = original_name, ""

        candidate = f"{base} - Copy{ext}"
        idx = 2
        while candidate in existing:
            candidate = f"{base} - Copy ({idx}){ext}"
            idx += 1
        return candidate

    def _copy_node_recursive(self, source: INode, dest_parent: INode, target_name: Optional[str] = None) -> Tuple[bool, str]:
        """Deep-copy a node (and children) under dest_parent."""
        item_name = target_name or source.name
        if source.node_type == NodeType.FILE:
            # Check duplicate same-type
            for cid in dest_parent.children:
                c = self.inodes[cid]
                if c.name == item_name and c.node_type == NodeType.FILE:
                    return False, f"File sudah ada di tujuan: {item_name}"

            content = source.content
            content_size = len(content.encode('utf-8'))
            blocks_needed = math.ceil(content_size / self.disk.block_size) if content_size > 0 else 1
            allocated = self.disk.allocate_blocks(blocks_needed)
            if allocated is None:
                return False, "Disk penuh, tidak bisa copy"

            new_node = self._create_inode(item_name, NodeType.FILE, dest_parent.inode_id)
            new_node.content = content
            new_node.blocks = allocated
            new_node.update_size(content_size)
            new_node.is_favorite = source.is_favorite
            return True, "OK"
        else:
            # Directory
            for cid in dest_parent.children:
                c = self.inodes[cid]
                if c.name == item_name and c.node_type == NodeType.DIRECTORY:
                    return False, f"Folder sudah ada di tujuan: {item_name}"

            new_dir = self._create_inode(item_name, NodeType.DIRECTORY, dest_parent.inode_id)
            new_dir.is_favorite = source.is_favorite

            for child_id in source.children:
                child = self.inodes[child_id]
                ok, msg = self._copy_node_recursive(child, new_dir)
                if not ok:
                    return False, msg
            return True, "OK"

    def copy(self, src_path: str, dest_path: str, node_type: Any = None, new_name: Optional[str] = None) -> Tuple[bool, str]:
        """Copy file or directory to destination folder."""
        if src_path == '/':
            return False, "Tidak bisa copy root"
        try:
            src_node = self._find_inode_by_path(src_path, node_type)
        except ValueError as e:
            return False, str(e)
        if not src_node:
            return False, f"Sumber tidak ditemukan: {src_path}"

        try:
            dest_node = self._find_inode_by_path(dest_path, NodeType.DIRECTORY)
        except ValueError as e:
            return False, str(e)
        if not dest_node:
            return False, f"Folder tujuan tidak ditemukan: {dest_path}"
        if dest_node.node_type != NodeType.DIRECTORY:
            return False, f"Tujuan bukan folder: {dest_path}"

        # Prevent copy into self or child of self
        if src_node.node_type == NodeType.DIRECTORY:
            check = dest_node
            while check.parent_id is not None:
                if check.inode_id == src_node.inode_id:
                    return False, "Tidak bisa copy folder ke dalam dirinya sendiri"
                check = self.inodes[check.parent_id]
            if dest_node.inode_id == src_node.inode_id:
                return False, "Tidak bisa copy folder ke dalam dirinya sendiri"

        target_name = new_name or self._generate_copy_name(dest_node, src_node.name, src_node.node_type)
        ok, msg = self._copy_node_recursive(src_node, dest_node, target_name=target_name)
        if not ok:
            return False, msg
        return True, f"Berhasil copy ke {dest_path}"

    def move(self, src_path: str, dest_path: str, node_type: Any = None) -> Tuple[bool, str]:
        """Move file or directory to destination folder."""
        if src_path == '/':
            return False, "Tidak bisa move root"
        try:
            src_node = self._find_inode_by_path(src_path, node_type)
        except ValueError as e:
            return False, str(e)
        if not src_node:
            return False, f"Sumber tidak ditemukan: {src_path}"

        try:
            dest_node = self._find_inode_by_path(dest_path, NodeType.DIRECTORY)
        except ValueError as e:
            return False, str(e)
        if not dest_node:
            return False, f"Folder tujuan tidak ditemukan: {dest_path}"
        if dest_node.node_type != NodeType.DIRECTORY:
            return False, f"Tujuan bukan folder: {dest_path}"

        # Already in same parent?
        if src_node.parent_id == dest_node.inode_id:
            return False, "Sudah berada di folder tujuan"

        # Prevent move into self or child
        if src_node.node_type == NodeType.DIRECTORY:
            check = dest_node
            while check.parent_id is not None:
                if check.inode_id == src_node.inode_id:
                    return False, "Tidak bisa move folder ke dalam dirinya sendiri"
                check = self.inodes[check.parent_id]
            if dest_node.inode_id == src_node.inode_id:
                return False, "Tidak bisa move folder ke dalam dirinya sendiri"

        # Check duplicate
        for cid in dest_node.children:
            c = self.inodes[cid]
            if c.name == src_node.name and c.node_type == src_node.node_type:
                return False, f"Nama sudah ada di tujuan: {src_node.name}"

        # Detach from old parent
        old_parent = self.inodes[src_node.parent_id]
        old_parent.remove_child(src_node.inode_id)

        # Attach to new parent
        src_node.parent_id = dest_node.inode_id
        dest_node.add_child(src_node.inode_id)
        src_node.modified_at = datetime.now()

        return True, f"Berhasil move ke {dest_path}"

    def rename(self, old_path: str, new_name: str, node_type: Any = None) -> Tuple[bool, str]:
        """Rename file or directory"""
        try:
            node = self._find_inode_by_path(old_path, node_type)
        except ValueError as e:
            return False, str(e)
        if not node:
            return False, f"Path not found: {old_path}"
            
        if node.inode_id == self.root.inode_id:
            return False, "Cannot rename root directory"
            
        valid, error = self._validate_name(new_name)
        if not valid:
            return False, error

        # Check if new name already exists in parent
        if node.parent_id:
            parent = self.inodes[node.parent_id]
            for child_id in parent.children:
                child = self.inodes[child_id]
                if child_id != node.inode_id and child.name == new_name and child.node_type == node.node_type:
                    return False, f"Name already exists: {new_name}"
                    
        node.name = new_name
        node.modified_at = datetime.now()
        
        return True, f"Renamed to: {new_name}"
        
    def get_stats(self) -> Dict[str, Any]:
        """Get VFS statistics"""
        total_files = sum(1 for node in self.inodes.values() if node.node_type == NodeType.FILE)
        total_dirs = sum(1 for node in self.inodes.values() if node.node_type == NodeType.DIRECTORY)
        
        return {
            'disk': self.disk.get_disk_usage(),
            'total_files': total_files,
            'total_directories': total_dirs,
            'total_inodes': len(self.inodes)
        }
        
    def save_to_file(self, filepath: str):
        """Save VFS state to JSON file"""
        data = {
            'disk': self.disk.to_dict(),
            'inodes': {iid: inode.to_dict() for iid, inode in self.inodes.items()},
            'next_inode_id': self.next_inode_id,
            'root_id': self.root.inode_id
        }
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
            
    @classmethod
    def load_from_file(cls, filepath: str) -> 'VirtualFileSystem':
        """Load VFS state from JSON file"""
        with open(filepath, 'r') as f:
            data = json.load(f)
            
        vfs = cls.__new__(cls)
        vfs.disk = VirtualDisk.from_dict(data['disk'])
        vfs.inodes = {int(iid): INode.from_dict(idata) for iid, idata in data['inodes'].items()}
        vfs.next_inode_id = data['next_inode_id']
        vfs.root = vfs.inodes[data['root_id']]
        
        return vfs
