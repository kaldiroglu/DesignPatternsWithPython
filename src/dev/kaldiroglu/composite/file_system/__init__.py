"""A file system: files, links and directories, and questions answered for a whole subtree.

`storage` holds the `Storage` protocol, the `StorageContainer` protocol for child
management, and `StorageElement`, the base every element shares. `elements` holds the
leaves (`File`, `Alias`, `ShortCut`) and the Composite, `Directory`, with its cached size
and its depth-first walk. `disk_report` holds the client, the sample tree and the runs.
"""
