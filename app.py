from flask import Flask, render_template, request, redirect, session, url_for, flash
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'supersecretkey'
DB_NAME = 'student_portal.db'

def init_db():
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.cursor()
        cur.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL
            )''')
        cur.execute('''
            CREATE TABLE IF NOT EXISTS marks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id INTEGER,
                subject TEXT NOT NULL,
                marks INTEGER NOT NULL,
                FOREIGN KEY(student_id) REFERENCES users(id)
            )''')
        conn.commit()

@app.route('/')
def home():
    return redirect('/login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = 'student'
        try:
            with sqlite3.connect(DB_NAME) as conn:
                cur = conn.cursor()
                cur.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
                            (username, password, role))
                conn.commit()
                flash('Registration successful. Please login.')
                return redirect('/login')
        except:
            flash('Username already exists.')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        uname = request.form['username']
        pwd = request.form['password']
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("SELECT * FROM users WHERE username=? AND password=?", (uname, pwd))
            user = cur.fetchone()
            if user:
                session['user_id'] = user[0]
                session['username'] = user[1]
                session['role'] = user[3]
                return redirect('/admin_dashboard' if user[3] == 'admin' else '/dashboard')
            else:
                flash('Invalid credentials.')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session or session['role'] != 'student':
        return redirect('/login')
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.cursor()
        cur.execute("SELECT subject, marks FROM marks WHERE student_id=?", (session['user_id'],))
        results = cur.fetchall()
    return render_template('dashboard.html', results=results, username=session['username'])

@app.route('/admin_dashboard')
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect('/login')
    with sqlite3.connect(DB_NAME) as conn:
        cur = conn.cursor()
        cur.execute("SELECT id, username FROM users WHERE role='student'")
        students = cur.fetchall()
    return render_template('admin_dashboard.html', students=students)

@app.route('/add_marks/<int:student_id>', methods=['GET', 'POST'])
def add_marks(student_id):
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect('/login')
    if request.method == 'POST':
        subject = request.form['subject']
        marks = request.form['marks']
        with sqlite3.connect(DB_NAME) as conn:
            cur = conn.cursor()
            cur.execute("INSERT INTO marks (student_id, subject, marks) VALUES (?, ?, ?)",
                        (student_id, subject, marks))
            conn.commit()
        return redirect('/admin_dashboard')
    return render_template('add_marks.html', student_id=student_id)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

if __name__ == '__main__':
    if not os.path.exists(DB_NAME):
        init_db()
    app.run(debug=True)
