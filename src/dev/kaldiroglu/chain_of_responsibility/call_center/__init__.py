"""A call center: standard, gold and VIP desks in a chain.

Every call reaches the first desk. A desk answers the customers it serves and passes the
others to the next desk. A higher desk also serves lower customers, so more than one desk
may answer a call, and the order of the desks decides which one does. `desks` holds the
desks, the customers and both runs.
"""
