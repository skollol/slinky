from flask import Blueprint, render_template, session, redirect, url_for
from database import get_db

bp = Blueprint('user', __name__)

@bp.route('/links')
def my_links():
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
        
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM links WHERE owner_username = %s", (session.get('user_id'),))
    links = cursor.fetchall()
    cursor.close()
    
    return render_template('links.html', links=links)
