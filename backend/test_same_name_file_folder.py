from vfs import VirtualFileSystem

vfs = VirtualFileSystem()
assert vfs.create_directory('/zaa')[0]
assert vfs.create_file('/zaa', 'ok')[0]
assert vfs.list_directory('/')[0]
entries = vfs.list_directory('/')[2]
assert sorted((e['name'], e['type']) for e in entries) == [('zaa', 'directory'), ('zaa', 'file')]
assert vfs.read_file('/zaa') == (True, 'Success', 'ok')
assert vfs.get_metadata('/zaa', 'directory')[2]['type'] == 'directory'
assert vfs.get_metadata('/zaa', 'file')[2]['type'] == 'file'
assert vfs.delete('/zaa', 'file')[0]
assert vfs.get_metadata('/zaa', 'directory')[0]
print('same-name file/folder ok')
