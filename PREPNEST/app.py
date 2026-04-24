from flask import Flask, render_template, request, redirect
import mysql.connector
import matplotlib.pyplot as plt
import os

app = Flask(__name__)

# DB connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="",
    database="prepnest",
    port=3307
    
)

cursor = db.cursor(dictionary=True)

# ---------------- SEARCH ----------------
@app.route('/search', methods=['POST'])
def search():
    question = request.form['question']

    cursor.execute(
        "SELECT * FROM questions WHERE question LIKE %s",
        ('%' + question + '%',)
    )
    result = cursor.fetchone()

    if result:
        cursor.execute(
            "UPDATE questions SET count = count + 1 WHERE id = %s",
            (result['id'],)
        )
        db.commit()

        return render_template("questions.html", result=result)
    else:
        return "Question not found"


# ---------------- HOME ----------------
@app.route('/')
def home():
    return render_template("index.html")


# ---------------- REGISTER PAGE ----------------
@app.route('/register')
def register_page():
    return render_template("register.html")


# ---------------- REGISTER ----------------
@app.route('/register', methods=['POST'])
def register():
    username = request.form['username']
    password = request.form['password']

    query = "INSERT INTO users (username, password) VALUES (%s, %s)"
    cursor.execute(query, (username, password))
    db.commit()

    return redirect('/')


# ---------------- LOGIN ----------------
@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']

    query = "SELECT * FROM users WHERE username=%s AND password=%s"
    cursor.execute(query, (username, password))
    user = cursor.fetchone()

    if user:
        return redirect('/dashboard')
    else:
        return "Invalid Login"


# ---------------- DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    # ✅ ONLY GRAPH QUERY (keep this)
    cursor.execute("""
        SELECT subject, SUM(`count`) as total
        FROM questions
        GROUP BY subject
        ORDER BY total DESC
    """)

    topic_data = cursor.fetchall()

    subjects = [d['subject'] for d in topic_data]
    counts = [d['total'] for d in topic_data]

    if not os.path.exists("static"):
        os.makedirs("static")

    plt.figure(figsize=(8, 5))
    plt.bar(subjects, counts)
    plt.title("Frequently Asked Topics")
    plt.savefig("static/topic_graph.png")
    plt.close()

    # ❌ REMOVED: question SELECT query here

    return render_template("dashboard.html")


# ---------------- TOP QUESTIONS ----------------
@app.route('/top-questions')
def top_questions():
    cursor.execute("""
        SELECT question, count
        FROM questions
        WHERE count > 0
        ORDER BY count DESC
        LIMIT 10
    """)
    data = cursor.fetchall()

    return render_template("top_questions.html", questions=data)


# ---------------- SUBJECT QUESTIONS ----------------
@app.route('/questions/<subject>')
def questions(subject):
    query = "SELECT question FROM questions WHERE subject=%s"
    cursor.execute(query, (subject,))
    data = cursor.fetchall()

    return render_template("questions.html", questions=data, subject=subject)


# ---------------- RUN ----------------
if __name__ == '__main__':
    app.run(debug=True)