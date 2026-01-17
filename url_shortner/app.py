from flask import Flask, render_template, request, redirect, flash
import mysql.connector # SQLite ki jagah MySQL use kar rahe hain
import string
import random

app = Flask(__name__)
app.secret_key = "secret_key_for_session"

# MySQL Configuration
db_config = {
    'host': 'localhost',
    'user': 'root',      
    'password': 'pitusql',      
    'database': 'url_shortener_db' 
}

def get_db_connection():
    conn = mysql.connector.connect(**db_config)
    return conn

def generate_short_code(length=6):
    chars = string.ascii_letters + string.digits
    return ''.join(random.choice(chars) for _ in range(length))

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        original_url = request.form['url']
        if not original_url:
            flash('Please enter a URL!')
            return redirect('/')

        short_code = generate_short_code()
        
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute('INSERT INTO urls (original_url, short_code) VALUES (%s, %s)',
                         (original_url, short_code))
            conn.commit()
        except mysql.connector.Error as err:
            print(f"Error: {err}")
        finally:
            cursor.close()
            conn.close()
        
        short_url = request.host_url + short_code
        return render_template('index.html', short_url=short_url)

    return render_template('index.html')

@app.route('/<short_code>')
def redirect_to_url(short_code):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT original_url FROM urls WHERE short_code = %s', (short_code,))
    url_data = cursor.fetchone()
    cursor.close()
    conn.close()
    
    if url_data:
        return redirect(url_data['original_url'])
    return "URL Not Found", 404

if __name__ == '__main__':
    app.run(debug=True)