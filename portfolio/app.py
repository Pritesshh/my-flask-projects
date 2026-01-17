from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)
app.secret_key = "pritesh_portfolio_key"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/contact', methods=['POST'])
def contact():
    name = request.form.get('name')
    print(f"Message received from: {name}") 
    return f"<h1>Thanks {name}!</h1><p>Message sent successfully. <a href='/'>Go back</a></p>"

if __name__ == '__main__':
    app.run(debug=True)