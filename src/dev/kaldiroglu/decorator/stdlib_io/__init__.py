"""The standard library's own Decorator: `io` streams, `gzip.GzipFile` wrapping a file, and
one invoice written through two stacks of them.

`invoice` holds the two functions that write and read the invoice, and the run that puts
them over a plain stack and a compressed one.
"""
