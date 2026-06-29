from flask import Flask, render_template

app = Flask(__name__)

## python app.py

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/vesture")
def vesture():
    return render_template("vesture.html")

@app.route("/galerija")
def galerija():
    return render_template("galerija.html")

if __name__ == "__main__":
    app.run(debug=True)