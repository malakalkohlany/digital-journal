from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
@app.route("/login")
def login():
    return render_template("login.html")

@app.route("/overview")
@app.route("/overview")
def overview():
    return render_template("overview.html")


@app.route("/management")
def management():
    return render_template("management.html")

if __name__ == "__main__":
    app.run(debug=True)
