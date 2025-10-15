from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# --- Database Setup ---
def init_db():
    conn = sqlite3.connect('tasks.db')
    conn.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            status TEXT NOT NULL
        )
    ''')
    conn.close()

init_db()


# --- Routes ---
@app.route('/')
def index():
    conn = sqlite3.connect('tasks.db')
    cur = conn.cursor()
    cur.execute("SELECT * FROM tasks")
    tasks = cur.fetchall()
    conn.close()
    return render_template('index.html', tasks=tasks)

@app.route('/add', methods=['POST'])
def add():
    title = request.form['title']
    due_date = request.form.get('due_date', None)
    conn = sqlite3.connect('tasks.db')
    conn.execute("INSERT INTO tasks (title, status, due_date) VALUES (?, ?, ?)", 
                 (title, 'Pending', due_date))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    conn = sqlite3.connect('tasks.db')
    cur = conn.cursor()

    if request.method == 'POST':
        title = request.form['title']
        status = request.form['status']
        due_date = request.form['due_date']
        cur.execute("UPDATE tasks SET title=?, status=?, due_date=? WHERE id=?", 
                    (title, status, due_date, id))
        conn.commit()
        conn.close()
        return redirect(url_for('index'))

    cur.execute("SELECT * FROM tasks WHERE id=?", (id,))
    task = cur.fetchone()
    conn.close()
    return render_template('edit.html', task=task)

@app.route('/delete/<int:id>')
def delete(id):
    conn = sqlite3.connect('tasks.db')
    conn.execute("DELETE FROM tasks WHERE id=?", (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/toggle/<int:id>')
def toggle(id):
    conn = sqlite3.connect('tasks.db')
    cur = conn.cursor()
    cur.execute("SELECT status FROM tasks WHERE id=?", (id,))
    status = cur.fetchone()[0]

    new_status = 'Completed' if status == 'Pending' else 'Pending'

    cur.execute("UPDATE tasks SET status=? WHERE id=?", (new_status, id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))


if __name__ == '__main__':
    app.run(debug=True)

