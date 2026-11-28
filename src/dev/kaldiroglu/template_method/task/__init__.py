"""A repeated task: prepare, then the task as many times as asked with a wait between, then
clean up.

`repeated` holds `Task`, whose `run` is the template method, the three tasks `Fax`, `Print`
and `Scan`, and the client that prints ten times.
"""
