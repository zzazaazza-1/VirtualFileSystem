from vfs import VirtualFileSystem

vfs = VirtualFileSystem()
vfs.create_directory('/docs')
vfs.create_directory('/backup')
vfs.create_file('/docs/note.txt', 'halo dunia')

# Test Copy file
ok, msg = vfs.copy('/docs/note.txt', '/backup', 'file')
assert ok, f"Copy file failed: {msg}"
ok, msg, content = vfs.read_file('/backup/note.txt')
assert ok and content == 'halo dunia', "Content mismatch after copy"

# Test Move file
vfs.create_directory('/archive')
ok, msg = vfs.move('/backup/note.txt', '/archive', 'file')
assert ok, f"Move file failed: {msg}"
assert not vfs.read_file('/backup/note.txt')[0], "Old file still exists after move"
assert vfs.read_file('/archive/note.txt')[0], "File missing in dest after move"

# Test Copy directory recursive
vfs.create_file('/docs/sub.txt', 'anak')
ok, msg = vfs.copy('/docs', '/backup', 'directory')
assert ok, f"Copy dir failed: {msg}"
assert vfs.read_file('/backup/docs/sub.txt')[1] == 'Success'

# Test Move directory
ok, msg = vfs.move('/docs', '/archive', 'directory')
assert ok, f"Move dir failed: {msg}"
assert vfs.read_file('/archive/docs/sub.txt')[1] == 'Success'

# Prevent self copy/move
assert not vfs.copy('/archive', '/archive', 'directory')[0]
assert not vfs.move('/archive', '/archive', 'directory')[0]

print("ALL COPY & MOVE TESTS PASSED!")
