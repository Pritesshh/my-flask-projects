from flask import Flask, render_template, request, redirect, session, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "netflix_secret_key"

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'pitusql' 
app.config['MYSQL_DB'] = 'netflix_clone'
app.config['MYSQL_PORT'] = 3306

mysql = MySQL(app)

# Yahan wahi naam likhna jo tune download kiya hai (e.g. stranger.jpg)
movies_to_add = [
    ('Stranger Things', 'Stranger-Things.jpg', 'Web Series'),
    ('Money Heist', 'Money-heist.jpg', 'Web Series'),
    ('Joker', 'Joker.jpg', 'Movie'),
    ('Avengers Endgame', 'endgame.jpg', 'Movie'),
    ('Squid Game', 'Squid-game.jpg', 'Web Series'),
    ('Witcher', 'witcher.jpg', 'Web Series'),
    ('Inception', 'Inception.jpg', 'Movie'),
    ('Interstellar', 'Interstellar.jpg', 'Movie'),
    ('The Lord of the Rings', 'the-lord-of-the-rings.jpg', 'Movie'),
    ('Sacred Games', 'sacred-games.jpg', 'Movie')
]

@app.route('/setup_db')
def setup_db():
    cursor = mysql.connection.cursor()
    # Purani table khatam karke nayi banayenge taaki data fresh ho
    cursor.execute("DROP TABLE IF EXISTS movies")
    cursor.execute("""
        CREATE TABLE movies (
            id INT AUTO_INCREMENT PRIMARY KEY,
            title VARCHAR(255),
            poster VARCHAR(255),
            category VARCHAR(100)
        )
    """)
    cursor.executemany("INSERT INTO movies (title, poster, category) VALUES (%s, %s, %s)", movies_to_add)
    mysql.connection.commit()
    cursor.close()
    return "<h1>Database Reset Success!</h1><a href='/library'>Check Movies</a>"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cursor = mysql.connection.cursor()
        cursor.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cursor.fetchone()
        cursor.close()
        if user:
            session['user'] = email
            return redirect(url_for('library'))
    return render_template('login.html')

@app.route('/library')
def library():
    if 'user' not in session: return redirect(url_for('login'))
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT title, poster FROM movies")
    movies = cursor.fetchall()
    cursor.close()
    return render_template('library.html', movies=movies)

if __name__ == '__main__':
    app.run(debug=True)