"""Not a flyweight: a pool of database connections, kept as the counter-example.

A connection pool is the thing most often called a flyweight that is not one. A flyweight
is held by many callers at the same time, and it is frozen, which makes that safe. A pooled
connection is held by one caller at a time, it changes, it carries a transaction, and it
must be given back. A flyweight saves memory; a pool saves the time of opening a
connection.

`connections` holds the pool, its connections, and the run.
"""
