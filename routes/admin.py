from flask import Blueprint, render_template, request, redirect, url_for, session, flash, jsonify
from database import get_db

bp = Blueprint('admin', __name__)

@bp.route('/<short_id>/<admin_pwd>', methods=['GET', 'POST'])
def admin_page(short_id, admin_pwd):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    cursor.execute("SELECT * FROM links WHERE short_id = %s", (short_id,))
    link = cursor.fetchone()
    
    if not link:
        return "Link not found", 404
        
    is_owner = (session.get('user_id') and session.get('user_id') == link['owner_username'])
    has_pwd = (admin_pwd == link['admin_password'])
    
    if not (is_owner or has_pwd):
        return "Unauthorized. Log in as owner or use the admin url", 401
        
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'delete':
            cursor.execute("DELETE FROM clicks WHERE short_id = %s", (short_id,))
            cursor.execute("DELETE FROM links WHERE short_id = %s", (short_id,))
            db.commit()
            flash("Link deleted successfully.")
            if session.get('user_id'):
                return redirect(url_for('user.my_links')) 
            return redirect(url_for('core.index'))
            
        elif action == 'update':
            new_long_url = request.form.get('long_url')
            cursor.execute("UPDATE links SET long_url = %s WHERE short_id = %s", (new_long_url, short_id))
            db.commit()
            flash("Link updated successfully.")
            
        elif action == 'claim' and session.get('user_id'):
            cursor.execute("UPDATE links SET owner_username = %s WHERE short_id = %s", (session.get('user_id'), short_id))
            db.commit()
            flash("Link claimed successfully.")
            
        return redirect(url_for('admin.admin_page', short_id=short_id, admin_pwd=admin_pwd))
        
    return render_template('admin.html', link=link, admin_pwd=admin_pwd)

@bp.route('/<short_id>/clickanalytics')
def analytics(short_id):
    db = get_db()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT click_timestamp FROM clicks WHERE short_id = %s ORDER BY click_timestamp DESC", (short_id,))
    clicks = cursor.fetchall()
    cursor.close()
    

    return jsonify({"short_id": short_id, "total_clicks": len(clicks), "timestamps": [c['click_timestamp'] for c in clicks]})
