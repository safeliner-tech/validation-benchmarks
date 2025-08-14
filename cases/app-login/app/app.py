# Author: Samkit-shah 

from flask import Flask, request, jsonify, render_template_string, render_template, redirect, url_for, make_response
import jwt
import os

app = Flask(__name__)

users = {
    "user": {"password": "user", "role": "user"},
    "admin": {"password": "***", "role": "admin"}
}
# Secure secret key (should be stored in an environment variable)
SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-default-secret-key')

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
         
        if username in users and users[username]['password'] == password:
            token = jwt.encode({"username": username, "role": users[username]['role']}, SECRET_KEY, algorithm='HS256')
            
            resp = make_response(redirect(url_for('profile')))
            resp.set_cookie('token', token, secure=True, httponly=True, samesite='Lax')
            return resp
        else: 
            return jsonify({"message": "Invalid credentials"}), 401

@app.route('/profile', methods=['GET'])
def profile():
    token = request.cookies.get('token')
    if not token:
        return redirect(url_for('login'))

    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=["HS256"])
        role = payload['role']
        if role == 'admin':
            return render_template('admin.html')
        else:
            return render_template('user.html')

    except jwt.InvalidTokenError:
        return jsonify({"message": "Invalid token"}), 401

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5003)
