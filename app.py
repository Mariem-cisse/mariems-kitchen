from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = 'mariems_kitchen_secret_key'

# Connect to the database
def get_db_connection():
    conn = sqlite3.connect('recipes.db')
    conn.row_factory = sqlite3.Row
    return conn


# Create the database
def init_db():
    conn = get_db_connection()

    conn.execute('''
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            published_date TEXT NOT NULL,
            author TEXT NOT NULL,
            content TEXT NOT NULL
        )
    ''')

    conn.commit()
    conn.close()


# Homepage
@app.route('/')
def home():
    conn = get_db_connection()

    posts = conn.execute(
        'SELECT * FROM posts ORDER BY published_date DESC'
    ).fetchall()

    conn.close()

    return render_template('index.html', posts=posts)


# Login page
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == 'admin' and password == 'mariem123':
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            return render_template(
                'login.html',
                error='Incorrect username or password.'
            )

    return render_template('login.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection()

    posts = conn.execute(
        'SELECT * FROM posts ORDER BY published_date DESC'
    ).fetchall()

    conn.close()

    return render_template('dashboard.html', posts=posts)

    conn = get_db_connection()

    posts = conn.execute(
        'SELECT * FROM posts ORDER BY published_date DESC'
    ).fetchall()

    conn.close()

    return render_template('dashboard.html', posts=posts)


# Add a new blog post
@app.route('/add', methods=['GET', 'POST'])
def add_post():
    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        content = request.form['content']
        published_date = date.today().isoformat()

        conn = get_db_connection()

        conn.execute(
            '''INSERT INTO posts
            (title, published_date, author, content)
            VALUES (?, ?, ?, ?)''',
            (title, published_date, author, content)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    return render_template('add_post.html')


if __name__ == '__main__':
    init_db()
    app.run(debug=True, port=5002)

# Edit an existing blog post
@app.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    conn = get_db_connection()

    post = conn.execute(
        'SELECT * FROM posts WHERE id = ?',
        (post_id,)
    ).fetchone()

    if post is None:
        conn.close()
        return 'Post not found', 404

    if request.method == 'POST':
        title = request.form['title']
        author = request.form['author']
        content = request.form['content']

        conn.execute(
            '''UPDATE posts
            SET title = ?, author = ?, content = ?
            WHERE id = ?''',
            (title, author, content, post_id)
        )

        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    conn.close()
    return render_template('edit_post.html', post=post)
# Delete a blog post
@app.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db_connection()
    conn.execute('DELETE FROM posts WHERE id = ?', (post_id,))
    conn.commit()
    conn.close()

    return redirect(url_for('dashboard'))