from flask import Flask, render_template, request, redirect, url_for
from datetime import datetime
import sqlite3
import logging

app = Flask(__name__)

# Set up logging
logging.basicConfig(level=logging.DEBUG)

# Initialize SQLite database
def init_db():
    try:
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        c.execute('''CREATE TABLE IF NOT EXISTS tickets
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      user_name TEXT NOT NULL,
                      issue TEXT NOT NULL,
                      status TEXT NOT NULL,
                      created_at TIMESTAMP)''')
        conn.commit()
        conn.close()
        app.logger.info("Database initialized successfully")
    except Exception as e:
        app.logger.error(f"Error initializing database: {e}")

# Home route to display tickets and filter
@app.route('/', methods=['GET'])
def index():
    status_filter = request.args.get('status', 'all')
    try:
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        
        if status_filter == 'all':
            c.execute("SELECT * FROM tickets ORDER BY created_at DESC")
        else:
            c.execute("SELECT * FROM tickets WHERE status = ? ORDER BY created_at DESC", (status_filter,))
        
        tickets = c.fetchall()
        conn.close()
        return render_template('index.html', tickets=tickets, status_filter=status_filter)
    except Exception as e:
        app.logger.error(f"Error fetching tickets: {e}")
        return "Error loading tickets", 500

# Route to add a new ticket
@app.route('/add', methods=['POST'])
def add_ticket():
    try:
        user_name = request.form['user_name']
        issue = request.form['issue']
        status = 'open'
        created_at = datetime.now()
        
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        c.execute("INSERT INTO tickets (user_name, issue, status, created_at) VALUES (?, ?, ?, ?)",
                  (user_name, issue, status, created_at))
        conn.commit()
        conn.close()
        app.logger.info(f"Added ticket for {user_name}")
        return redirect(url_for('index'))
    except Exception as e:
        app.logger.error(f"Error adding ticket: {e}")
        return "Error adding ticket", 500

# Route to update ticket status
@app.route('/update/<int:ticket_id>', methods=['POST'])
def update_ticket(ticket_id):
    try:
        new_status = request.form['status']
        app.logger.debug(f"Updating ticket {ticket_id} to status {new_status}")
        conn = sqlite3.connect('tickets.db')
        c = conn.cursor()
        c.execute("UPDATE tickets SET status = ? WHERE id = ?", (new_status, ticket_id))
        if c.rowcount == 0:
            app.logger.warning(f"No ticket found with ID {ticket_id}")
        conn.commit()
        conn.close()
        app.logger.info(f"Updated ticket {ticket_id} to status {new_status}")
        return redirect(url_for('index'))
    except Exception as e:
        app.logger.error(f"Error updating ticket {ticket_id}: {e}")
        return "Error updating ticket", 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True)