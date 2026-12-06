# Design research

A static quote list satisfies the offline scope. Offset-based selection excludes
the active quote in one operation. Storing IDs preserves the selected order and
avoids copying quote text. Both reading and writing localStorage can fail, so
the UI uses an in-memory list and treats browser persistence as optional.
