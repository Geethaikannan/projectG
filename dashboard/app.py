from flask import Flask, render_template, request, redirect, url_for, flash, session
import requests

app = Flask(__name__)
app.secret_key = 'your-secret-key'  # In production, use environment variable

BACKEND_URL = "http://localhost:8000"

def login_required(f):
    def wrapper(*args, **kwargs):
        if 'token' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        try:
            response = requests.post(f"{BACKEND_URL}/admin/login", json={"username": username, "password": password}, timeout=10)
            if response.status_code == 200:
                data = response.json()
                session['token'] = data['access_token']
                return redirect(url_for('index'))
            else:
                flash("Invalid credentials")
        except:
            flash("Login failed")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('token', None)
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    headers = {"Authorization": f"Bearer {session['token']}"}
    try:
        response = requests.get(f"{BACKEND_URL}/devices", headers=headers)
        devices = response.json().get("devices", [])
    except:
        devices = []
    return render_template('index.html', devices=devices)

@app.route('/device/<device_id>')
@login_required
def device(device_id):
    headers = {"Authorization": f"Bearer {session['token']}"}
    device_info = None
    logs = []
    try:
        response = requests.get(f"{BACKEND_URL}/devices", headers=headers, timeout=10)
        devices = response.json().get("devices", [])
        device_info = next((d for d in devices if d['device_id'] == device_id), None)

        if device_info:
            response = requests.get(f"{BACKEND_URL}/activity/{device_id}", headers=headers, timeout=10)
            logs = response.json().get("logs", [])
    except:
        pass
    return render_template('device.html', device=device_info, logs=logs)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
