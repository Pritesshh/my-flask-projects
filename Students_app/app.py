from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "student_notes_pro_key"

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'pitusql' 
app.config['MYSQL_DB'] = 'student_app_db'
app.config['MYSQL_PORT'] = 3306

mysql = MySQL(app)

# FIXED: Ab sirf ek hi index route hai jo home page dikhayega
@app.route('/')
def index():
    if 'user' in session:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT username FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()
        cursor.close()
        if user:
            session['user'] = user[0]
            return redirect(url_for('dashboard'))
        else:
            flash("Invalid Username or Password!")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        cursor = mysql.connection.cursor()
        try:
            cursor.execute("SELECT * FROM users WHERE username=%s", [username])
            if cursor.fetchone():
                flash("This username is already taken!")
            else:
                cursor.execute("INSERT INTO users (username, password) VALUES (%s, %s)", (username, password))
                mysql.connection.commit()
                flash("Registration Successful! Now Login.")
                return redirect(url_for('login'))
        except Exception as e:
            flash("Error: " + str(e))
        finally:
            cursor.close()
    return render_template('register.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT id, title, status FROM tasks WHERE user_email=%s", [session['user']])
    tasks = cursor.fetchall()
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_email=%s AND status=1", [session['user']])
    done_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM tasks WHERE user_email=%s AND status=0", [session['user']])
    pending_count = cursor.fetchone()[0]
    cursor.close()
    return render_template('dashboard.html', tasks=tasks, done=done_count, pending=pending_count)

@app.route('/add_task', methods=['POST'])
def add_task():
    if 'user' in session:
        title = request.form['title']
        cursor = mysql.connection.cursor()
        cursor.execute("INSERT INTO tasks (title, user_email) VALUES (%s, %s)", (title, session['user']))
        mysql.connection.commit()
        cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/update_task/<int:id>')
def update_task(id):
    cursor = mysql.connection.cursor()
    cursor.execute("UPDATE tasks SET status = NOT status WHERE id=%s", [id])
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/delete_task/<int:id>')
def delete_task(id):
    cursor = mysql.connection.cursor()
    cursor.execute("DELETE FROM tasks WHERE id=%s", [id])
    mysql.connection.commit()
    cursor.close()
    return redirect(url_for('dashboard'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)