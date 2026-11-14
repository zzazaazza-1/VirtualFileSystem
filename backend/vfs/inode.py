"""
INode - Metadata struktur untuk file dan directory
"""
from datetime import datetime
from typing import Dict, List, Optional, Any
from enum import Enum


class NodeType(Enum):
    """Type of file system node"""
    FILE = "file"
    DIRECTORY = "directory"


class INode:
    """Represents a file or directory in the VFS"""
    
    def __init__(self, 
                 name: str, 
                 node_type: NodeType,
                 parent_id: Optional[int] = None,
                 inode_id: Optional[int] = None):
        """
        Initialize INode
        
        Args:
            name: Name of file or directory
            node_type: Type (FILE or DIRECTORY)
            parent_id: ID of parent directory (None for root)
            inode_id: Unique identifier
        """
        self.inode_id = inode_id
        self.name = name
        self.node_type = node_type
        self.parent_id = parent_id
        
        # Metadata
        self.created_at = datetime.now()
        self.modified_at = datetime.now()
        self.size = 0  # Size in bytes
        
        # For files - block allocation
        self.blocks: List[int] = []
        
        # For files - actual content (simplified, in real VFS this would be in blocks)
        self.content: str = ""
        
        # For directories - child nodes
        self.children: List[int] = []  # List of child inode IDs
        
        # Permissions (simplified)
        self.permissions = "rwx"
        
        # Favorites
        self.is_favorite: bool = False
        
    def add_child(self, child_id: int):
        """Add child to directory"""
        if self.node_type == NodeType.DIRECTORY and child_id not in self.children:
            self.children.append(child_id)
            
    def remove_child(self, child_id: int):
        """Remove child from directory"""
        if self.node_type == NodeType.DIRECTORY and child_id in self.children:
            self.children.remove(child_id)
            
    def update_size(self, size: int):
        """Update file size and modified time"""
        self.size = size
        self.modified_at = datetime.now()
        
    def to_dict(self) -> Dict[str, Any]:
        """Serialize INode to dictionary"""
        return {
            'inode_id': self.inode_id,
            'name': self.name,
            'node_type': self.node_type.value,
            'parent_id': self.parent_id,
            'created_at': self.created_at.isoformat(),
            'modified_at': self.modified_at.isoformat(),
            'size': self.size,
            'blocks': self.blocks,
            'content': self.content,
            'children': self.children,
            'permissions': self.permissions,
            'is_favorite': self.is_favorite
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'INode':
        """Deserialize INode from dictionary"""
        node_type = NodeType.FILE if data['node_type'] == 'file' else NodeType.DIRECTORY
        node = cls(
            name=data['name'],
            node_type=node_type,
            parent_id=data.get('parent_id'),
            inode_id=data.get('inode_id')
        )
        
        node.created_at = datetime.fromisoformat(data['created_at'])
        node.modified_at = datetime.fromisoformat(data['modified_at'])
        node.size = data['size']
        node.blocks = data['blocks']
        node.content = data.get('content', '')
        node.children = data['children']
        node.permissions = data.get('permissions', 'rwx')
        node.is_favorite = data.get('is_favorite', False)
        
        return node
