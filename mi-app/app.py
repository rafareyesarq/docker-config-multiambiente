from flask import Flask
import os

app = Flask(__name__)

@app.route("/")
def hola():
    mensaje = os.environ.get("MENSAJE", "Hola")
    return f"<h1>{mensaje}</h1>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)