from flask import Flask, request, render_template_string

app = Flask(__name__)

LOGIN_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>HTTP Login Demo</title>
</head>
<body>
    <h2>Login</h2>

    <form method="POST" action="/login">
        <label>Username:</label><br>
        <input type="text" name="username"><br><br>

        <label>Password:</label><br>
        <input type="password" name="password"><br><br>

        <input type="submit" value="Login">
    </form>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(LOGIN_PAGE)

@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username")
    password = request.form.get("password")

    print(f"[+] Username: {username}")
    print(f"[+] Password: {password}")

    return f"""
    <h3>Login received</h3>
    <p>Username: {username}</p>
    <p>Password: {password}</p>
    """

if __name__ == "__main__":
    # Runs on HTTP (not HTTPS)
    app.run(host="0.0.0.0", port=80, debug=True)
