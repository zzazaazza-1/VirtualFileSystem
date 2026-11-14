"""
Virtual Disk - Simulasi disk dengan block allocation
"""
import json
from datetime import datetime
from typing import Dict, List, Optional, Any


class VirtualDisk:
    """Simulasi disk virtual dengan block allocation"""
    
    def __init__(self, total_blocks: int = 1024, block_size: int = 4096):
        """
        Initialize virtual disk
        
        Args:
            total_blocks: Total number of blocks
            block_size: Size of each block in bytes
        """
        self.total_blocks = total_blocks
        self.block_size = block_size
        self.total_size = total_blocks * block_size
        
        # Block allocation table - True = used, False = free
        self.block_allocation = [False] * total_blocks
        
        # Reserve first 10 blocks for system/metadata
        for i in range(10):
            self.block_allocation[i] = True
            
        self.used_blocks = 10
        
    def allocate_blocks(self, num_blocks: int) -> Optional[List[int]]:
        """
        Allocate contiguous or fragmented blocks
        
        Args:
            num_blocks: Number of blocks needed
            
        Returns:
            List of allocated block indices or None if not enough space
        """
        if self.used_blocks + num_blocks > self.total_blocks:
            return None
            
        allocated = []
        for i in range(len(self.block_allocation)):
            if not self.block_allocation[i]:
                allocated.append(i)
                self.block_allocation[i] = True
                if len(allocated) == num_blocks:
                    break
                    
        self.used_blocks += num_blocks
        return allocated
        
    def free_blocks(self, block_indices: List[int]):
        """Free allocated blocks"""
        for idx in block_indices:
            if 0 <= idx < self.total_blocks and self.block_allocation[idx]:
                self.block_allocation[idx] = False
                self.used_blocks -= 1
                
    def get_disk_usage(self) -> Dict[str, Any]:
        """Get disk usage statistics"""
        used_size = self.used_blocks * self.block_size
        free_size = (self.total_blocks - self.used_blocks) * self.block_size
        
        return {
            'total_size': self.total_size,
            'used_size': used_size,
            'free_size': free_size,
            'total_blocks': self.total_blocks,
            'used_blocks': self.used_blocks,
            'free_blocks': self.total_blocks - self.used_blocks,
            'block_size': self.block_size,
            'usage_percent': round((self.used_blocks / self.total_blocks) * 100, 2)
        }
        
    def to_dict(self) -> Dict[str, Any]:
        """Serialize disk to dictionary"""
        return {
            'total_blocks': self.total_blocks,
            'block_size': self.block_size,
            'block_allocation': self.block_allocation,
            'used_blocks': self.used_blocks
        }
        
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'VirtualDisk':
        """Deserialize disk from dictionary"""
        disk = cls(data['total_blocks'], data['block_size'])
        disk.block_allocation = data['block_allocation']
        disk.used_blocks = data['used_blocks']
        return disk
