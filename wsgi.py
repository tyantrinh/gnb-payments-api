import os

from gnb import create_app

app = create_app()

if __name__ == "__main__":
    debug = os.environ.get("GNB_DEBUG") == "1"
    app.run(host="127.0.0.1" if debug else "0.0.0.0", port=8080, debug=debug)
