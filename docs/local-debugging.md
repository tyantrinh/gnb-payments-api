# Local Flask debugging

`.venv/bin/python wsgi.py` starts with debugging off. To enable the debugger and
reloader for local development only, run:

```sh
GNB_DEBUG=1 .venv/bin/python wsgi.py
```

Debug mode listens only on `127.0.0.1:8080`. Other values leave debugging off.
Importing `wsgi:app` does not enable debugging, even when `GNB_DEBUG=1`.
