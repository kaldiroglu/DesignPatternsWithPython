"""GoF's own example of the Facade pattern: a compiler subsystem, and `Compiler` in front of
it (Motivation, pp. 185–186; Sample Code, pp. 188–191).

`parsing` holds the scanner and the parser, `program` the parse tree and the builder that
makes it, and `generators` the code generators and the stream they write to. Those three
modules are the subsystem. `compiler` holds the Facade, `Compiler`, and `clients` holds the
two runs: one client that uses only the facade, and one that also chooses a code generator.
"""
