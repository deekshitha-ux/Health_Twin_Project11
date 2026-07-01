from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "healthproject"

def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():

    conn = get_db_connection()

    cur = conn.cursor()

    cur.execute('''
        CREATE TABLE IF NOT EXISTS health_data (

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    sleep REAL,
    water REAL,
    exercise INTEGER,
    screen_time REAL,
    mood TEXT,

    heart_rate INTEGER,
    weight REAL,
    stress TEXT,
    steps INTEGER,

    score INTEGER,
    status TEXT
)
''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            username TEXT UNIQUE,

            password TEXT
        )
    ''')

    conn.commit()

    conn.close()

init_db()

@app.route('/')
def index():
    return render_template('index.html')
@app.route('/register', methods=['GET', 'POST'])

def register():

    if request.method == 'POST':

        username = request.form['username']

        password = request.form['password']

        conn = get_db_connection()

        cur = conn.cursor()

        cur.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )

        conn.commit()

        conn.close()

        return redirect('/login')

    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        user = cur.fetchone()
        conn.close()

        if user:
            session['user'] = username

            return redirect('/')
        else:
            return "Invalid Username or Password"

    return render_template('login.html')

@app.route('/logout')

def logout():

    session.pop('user', None)

    return redirect('/login')

@app.route('/submit', methods=['POST'])
def submit():

    sleep = float(request.form['sleep'])
    water = float(request.form['water'])
    exercise = int(request.form['exercise'])
    screen_time = float(request.form['screen_time'])
    mood = request.form['mood']
    heart_rate = int(request.form.get('heart_rate', 0))
    stress = request.form.get('stress', 'Low')
    steps = int(request.form.get('steps', 0))

    height = float(request.form['height'])
    weight = float(request.form['weight'])

    score = 0

    recommendation = ""

    if water < 2:
        recommendation += "Drink more water. "

    if sleep < 6:
        recommendation += "Improve sleep schedule. "

    if screen_time > 6:
        recommendation += "Reduce screen time. "

    if exercise < 20:
        recommendation += "Exercise more daily. "

    bmi = weight / (height * height)

    if sleep >= 7:
        score += 25

    if water >= 2:
        score += 25

    if exercise >= 30:
        score += 25

    if screen_time <= 4:
        score += 15

    if mood.lower() == "good":
        score += 10

    recommendations = []

    if sleep < 7:
        recommendations.append("Improve your sleep schedule.")

    if water < 2:
        recommendations.append("Drink more water.")

    if exercise < 30:
        recommendations.append("Exercise daily.")

    if screen_time > 4:
        recommendations.append("Reduce screen time.")

    if mood.lower() == "bad":
        recommendations.append("Take care of your mental wellness.")

    if score >= 75:
        status = "Healthy"

    elif score >= 50:
        status = "Warning"

    else:
        status = "Critical"

    conn = get_db_connection()
    cur = conn.cursor()

    cur.execute('''
        INSERT INTO health_data
        (sleep, water, exercise, screen_time, mood, heart_rate, weight, stress, steps, score, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (sleep, water, exercise, screen_time, mood, heart_rate, weight, stress, steps, score, status))

    conn.commit()

    conn.close()

    print("Health Data Saved Successfully")


    return redirect('/dashboard')

@app.route('/dashboard')
def dashboard():
    recommendation = "Maintain healthy habits and stay hydrated."

    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM health_data ORDER BY id DESC LIMIT 1")
    data = cur.fetchone()
    conn.close()
    return render_template('dashboard.html', data=data, recommendation=recommendation)
@app.route('/history')
def history():

    conn = sqlite3.connect('database.db')
    cur = conn.cursor()

    cur.execute("SELECT * FROM health_data ORDER BY id DESC")

    records = cur.fetchall()

    conn.close()

    return render_template('history.html', records=records)



if __name__ == '__main__':
    app.run(debug=True)

