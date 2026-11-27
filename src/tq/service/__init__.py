"""Application layer: one module per job, built from domain and storage.

``tasks`` holds ``TaskService`` (one method per user action), ``due_text`` reads
the text of a ``--due`` option, and ``opening`` builds a service on the real
database. Nothing is re-exported here: import each name from the module that
holds it. This layer knows the *sequence* of steps for each action (validate,
parse, store) but nothing about how the command line looks or how the database
works.
"""
