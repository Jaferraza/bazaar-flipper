from flask import Flask, jsonify
from db import catalog_count, initialize_database, list_catalog

app = Flask(__name__, static_folder=None)

@app.get("/api/status")
def status():
    return jsonify(
        mode="awaiting configuration rn",
        catalogcount = catalog_count()

    )

@app.get("/api/items/catalog")
def catalog():
    return jsonify(items=list_catalog())

if __name__ == "__main__":
    initialize_database()
    app.run(host="127.0.0.1", port=6767)
