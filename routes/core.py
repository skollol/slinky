import string
import random
import uuid
from sqids import Sqids
from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_db

bp = Blueprint('core', __name__)

# Initialize Sqids
sqids = Sqids(min_length=6)

def generate_short_id(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

@bp.route('/')
def index():
    return render_template('index.html')

@bp.route('/shorten', methods=['POST'])
def shorten():
    long_url = request.form.get('long_url')
    vanity = request.form.get('vanity', '').strip()
    is_lucky_draw = 1 if request.form.get('lucky_draw') else 0
    link_password = request.form.get('link_password', '').strip()
    
    if not long_url:
        flash("Long URL is required")
        return redirect(url_for('core.index'))
        
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    admin_password = generate_short_id(8)
    owner_username = session.get('user_id')
    link_lock_hash = generate_password_hash(link_password) if link_password else None
    
    try:
        if vanity:
            # Handle Vanity URL
            clean_vanity = vanity.lstrip('_').lstrip('#')
            short_id = f"_{clean_vanity}"
            
            cursor.execute(
                "INSERT INTO links (short_id, long_url, owner_username, admin_password, is_lucky_draw, link_lock_hash) VALUES (%s, %s, %s, %s, %s, %s)",
                (short_id, long_url, owner_username, admin_password, is_lucky_draw, link_lock_hash)
            )
            db.commit()
        else:
            # Handle Sqids Generation
            temp_id = f"tmp_{uuid.uuid4().hex[:10]}"
            cursor.execute(
                "INSERT INTO links (short_id, long_url, owner_username, admin_password, is_lucky_draw, link_lock_hash) VALUES (%s, %s, %s, %s, %s, %s)",
                (temp_id, long_url, owner_username, admin_password, is_lucky_draw, link_lock_hash)
            )
            
            db_id = cursor.lastrowid
            short_id = sqids.encode([db_id])
            
            cursor.execute(
                "UPDATE links SET short_id = %s WHERE id = %s",
                (short_id, db_id)
            )
            db.commit()

        return redirect(url_for('admin.admin_page', short_id=short_id, admin_pwd=admin_password))

    except Exception as e:
        db.rollback()
        flash("Short ID already in use or error occurred.")
        return redirect(url_for('core.index'))
    finally:
        cursor.close()

@bp.route('/imfeelinglucky')
def im_feeling_lucky():
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT short_id FROM links WHERE is_lucky_draw = 1 ORDER BY RAND() LIMIT 1")
    link = cursor.fetchone()
    cursor.close()
    
    if link:
        return redirect(url_for('core.redirect_link', short_id=link['short_id']))
    return "No lucky draw links available", 404

@bp.route('/<short_id>', methods=['GET', 'POST'])
def redirect_link(short_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM links WHERE short_id = %s", (short_id,))
    link = cursor.fetchone()
    
    if not link:
        cursor.close()
        return "Link not found", 404
        
    if link['link_lock_hash']:
        if request.method == 'POST':
            pwd = request.form.get('password')
            if not check_password_hash(link['link_lock_hash'], pwd):
                flash("Incorrect password")
                return render_template('password_prompt.html', short_id=short_id)
        else:
            return render_template('password_prompt.html', short_id=short_id)
            
    cursor.execute("INSERT INTO clicks (short_id) VALUES (%s)", (short_id,))
    db.commit()
    cursor.close()
    
    long_url = link['long_url']
    if not long_url.startswith(('http://', 'https://')):
        long_url = 'https://' + long_url

    return redirect(long_url)
