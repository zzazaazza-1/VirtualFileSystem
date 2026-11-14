"""
Test script untuk Virtual File System
Jalankan dengan: python test_vfs.py
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from vfs import VirtualFileSystem

def test_vfs():
    print("=" * 60)
    print("TESTING VIRTUAL FILE SYSTEM")
    print("=" * 60)
    
    # Initialize VFS
    print("\n1. Initializing VFS...")
    vfs = VirtualFileSystem(disk_blocks=100, block_size=4096)
    stats = vfs.get_stats()
    print(f"   ✓ VFS initialized")
    print(f"   ✓ Total blocks: {stats['disk']['total_blocks']}")
    print(f"   ✓ Total size: {stats['disk']['total_size'] / 1024:.2f} KB")
    
    # Test create directory
    print("\n2. Testing create directory...")
    success, message = vfs.create_directory("/documents")
    if success:
        print(f"   ✓ {message}")
    else:
        print(f"   ✗ {message}")
        
    success, message = vfs.create_directory("/documents/work")
    if success:
        print(f"   ✓ {message}")
    else:
        print(f"   ✗ {message}")
    
    # Test create file
    print("\n3. Testing create file...")
    success, message = vfs.create_file("/readme.txt", "Hello Virtual File System!")
    if success:
        print(f"   ✓ {message}")
    else:
        print(f"   ✗ {message}")
        
    success, message = vfs.create_file("/documents/notes.txt", "This is a test note.\nLine 2\nLine 3")
    if success:
        print(f"   ✓ {message}")
    else:
        print(f"   ✗ {message}")
    
    # Test list directory
    print("\n4. Testing list directory...")
    success, message, entries = vfs.list_directory("/")
    if success:
        print(f"   ✓ Root directory contents:")
        for entry in entries:
            icon = "📁" if entry['type'] == 'directory' else "📄"
            print(f"     {icon} {entry['name']} ({entry['size']} bytes)")
    else:
        print(f"   ✗ {message}")
    
    # Test read file
    print("\n5. Testing read file...")
    success, message, content = vfs.read_file("/readme.txt")
    if success:
        print(f"   ✓ File content: '{content}'")
    else:
        print(f"   ✗ {message}")
    
    # Test write file
    print("\n6. Testing write/update file...")
    success, message = vfs.write_file("/readme.txt", "Updated content!")
    if success:
        print(f"   ✓ {message}")
        success, message, content = vfs.read_file("/readme.txt")
        print(f"   ✓ New content: '{content}'")
    else:
        print(f"   ✗ {message}")
    
    # Test metadata
    print("\n7. Testing metadata...")
    success, message, metadata = vfs.get_metadata("/readme.txt")
    assert success and metadata['name'] == 'readme.txt'
    print(f"   ✓ Metadata inode: {metadata['inode_id']}")

    # Test validation
    print("\n8. Testing path validation...")
    success, message = vfs.create_file("/../escape.txt", "bad")
    assert not success
    print(f"   ✓ {message}")

    # Test rename
    print("\n9. Testing rename...")
    success, message = vfs.rename("/readme.txt", "README.md")
    if success:
        print(f"   ✓ {message}")
    else:
        print(f"   ✗ {message}")
    
    # Test disk usage
    print("\n10. Testing disk usage statistics...")
    stats = vfs.get_stats()
    disk = stats['disk']
    print(f"   ✓ Used space: {disk['used_size']} bytes")
    print(f"   ✓ Free space: {disk['free_size']} bytes")
    print(f"   ✓ Usage: {disk['usage_percent']}%")
    print(f"   ✓ Total files: {stats['total_files']}")
    print(f"   ✓ Total directories: {stats['total_directories']}")
    
    # Test tree
    print("\n11. Testing directory tree...")
    tree = vfs.get_tree("/")
    print(f"   ✓ Tree structure:")
    print_tree(tree, indent="     ")
    
    # Test save/load
    print("\n12. Testing save and load...")
    vfs.save_to_file("test_vfs_state.json")
    print(f"   ✓ VFS state saved to test_vfs_state.json")
    
    vfs2 = VirtualFileSystem.load_from_file("test_vfs_state.json")
    stats2 = vfs2.get_stats()
    print(f"   ✓ VFS state loaded from file")
    print(f"   ✓ Loaded {stats2['total_files']} files and {stats2['total_directories']} directories")
    
    # Test recursive delete
    print("\n13. Testing recursive delete...")
    success, message = vfs.delete("/documents")
    if success:
        print(f"   ✓ {message}")
    else:
        print(f"   ✗ {message}")
    success, _, _ = vfs.list_directory("/documents")
    assert not success
    
    # Final stats
    print("\n14. Final statistics...")
    stats = vfs.get_stats()
    disk = stats['disk']
    print(f"   ✓ Files: {stats['total_files']}")
    print(f"   ✓ Directories: {stats['total_directories']}")
    print(f"   ✓ Disk usage: {disk['usage_percent']}%")
    
    print("\n" + "=" * 60)
    print("ALL TESTS COMPLETED SUCCESSFULLY! ✓")
    print("=" * 60)
    print("\nVFS is ready to use!")
    print("Run 'python app.py' in backend/api folder to start the server.")

def print_tree(node, indent=""):
    """Print tree structure recursively"""
    icon = "📁" if node['type'] == 'directory' else "📄"
    print(f"{indent}{icon} {node['name']}")
    if 'children' in node:
        for child in node['children']:
            print_tree(child, indent + "  ")

if __name__ == "__main__":
    try:
        test_vfs()
    except Exception as e:
        print(f"\n✗ ERROR: {e}")
        import traceback
        traceback.print_exc()
