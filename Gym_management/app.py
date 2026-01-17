from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "gym_beast_pro_key"

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'pitusql' 
app.config['MYSQL_DB'] = 'gym_app_db'

mysql = MySQL(app)

@app.route('/')
def index():
    if 'gym_user' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        u = request.form.get('username')
        p = request.form.get('password')
        cursor = mysql.connection.cursor()
        try:
            cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (u, p))
            mysql.connection.commit()
            flash("Registration Successful! Please Login.")
            return redirect(url_for('login'))
        except Exception as e:
            flash("Username already exists!")
        finally:
            cursor.close()
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        u = request.form.get('username')
        p = request.form.get('password')
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT username FROM users WHERE username=%s AND password=%s", (u, p))
        user = cursor.fetchone()
        cursor.close()
        if user:
            session['gym_user'] = user[0]
            return redirect(url_for('dashboard'))
        flash("Invalid Credentials!")
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if 'gym_user' not in session: 
        return redirect(url_for('login'))
    
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, user_name, exercise, target_reps FROM workout_goals WHERE user_name=%s ORDER BY id DESC", [session['gym_user']])
    goals = cursor.fetchall()
    cursor.close()
    return render_template('dashboard.html', goals=goals)

@app.route('/add_goal', methods=['POST'])
def add_goal():
    if 'gym_user' in session:
        ex = request.form.get('exercise')
        reps = request.form.get('reps')
        cursor = mysql.connection.cursor()
        cursor.execute("INSERT INTO workout_goals (user_name, exercise, target_reps) VALUES (%s, %s, %s)", 
                       (session['gym_user'], ex, reps))
        mysql.connection.commit()
        cursor.close()
        flash("Workout Added Successfully!")
    return redirect(url_for('dashboard'))

@app.route('/complete_goal/<int:id>')
def complete_goal(id):
    if 'gym_user' in session:
        cursor = mysql.connection.cursor()
        cursor.execute("DELETE FROM workout_goals WHERE id=%s AND user_name=%s", (id, session['gym_user']))
        mysql.connection.commit()
        cursor.close()
        flash("Boom! Workout Completed! Keep Grinding 🔥")
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5001)