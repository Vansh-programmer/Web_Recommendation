from flask import Flask, render_template, request, redirect, session
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = 'secret'

# Database connection
db = mysql.connector.connect(
    host="localhost",
    user="pcapp",
    password="jaat",
    database="pc"
)
cursor = db.cursor()
print("✓ Connected to MySQL Database")

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ============================================
# USER ROUTES
# ============================================

@app.route('/')
def index():
    return render_template('dashboard.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        session['user_id'] = 1
        session['username'] = username
        return redirect('/')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        session['user_id'] = 1
        session['username'] = username
        return redirect('/')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

@app.route('/components/<category>')
def components(category):
    cursor.execute("SELECT id, name, category, socket, price, image FROM components WHERE category=%s", (category,))
    data = cursor.fetchall()
    return render_template("components.html", data=data)

@app.route('/add_to_cart/<int:id>')
def add_to_cart(id):
    if 'user_id' not in session:
        session['user_id'] = 1
    cursor.execute("INSERT INTO cart (userid, component_id) VALUES (%s, %s)", (session['user_id'], id))
    db.commit()
    return redirect('/cart')

import os

UPLOAD_FOLDER = 'static/uploads'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# ============================================
# ADMIN ROUTES
# ============================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if username == 'admin' and password == 'admin123':
            session['is_admin'] = True
            return redirect('/admin/components')
        return render_template('admin_login.html', error="Invalid admin credentials")
    return render_template('admin_login.html')

@app.route('/admin/components')
def admin_components():
    if not session.get('is_admin'):
        return redirect('/admin/login')
    cursor.execute("SELECT id, name, category, socket, price, image FROM components ORDER BY category, name")
    components = cursor.fetchall()
    return render_template('admin_components.html', components=components, total_components=len(components))

@app.route('/admin/dashboard')
def admin_dashboard():
    if not session.get('is_admin'):
        return redirect('/admin/login')
    return render_template('admin_dashboard.html')

@app.route('/admin/add_component', methods=['POST'])
def add_component():
    if not session.get('is_admin'):
        return redirect('/admin/login')
    
    name = request.form.get('name')
    category = request.form.get('category')
    socket = request.form.get('socket', '')
    price = request.form.get('price')
    
    image_filename = 'default.svg'
    if 'image' in request.files and request.files['image'].filename:
        image = request.files['image']
        image_filename = image.filename
        image.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))
    
    cursor.execute(
        "INSERT INTO components (name, category, socket, price, image) VALUES (%s, %s, %s, %s, %s)",
        (name, category, socket, price, image_filename)
    )
    db.commit()
    return redirect('/admin/components')

@app.route('/admin/update_component/<int:comp_id>', methods=['POST'])
def update_component(comp_id):
    if not session.get('is_admin'):
        return redirect('/admin/login')
    
    name = request.form.get('name')
    category = request.form.get('category')
    socket = request.form.get('socket', '')
    price = request.form.get('price')
    
    cursor.execute(
        "UPDATE components SET name=%s, category=%s, socket=%s, price=%s WHERE id=%s",
        (name, category, socket, price, comp_id)
    )
    db.commit()
    return redirect('/admin/components')

@app.route('/admin/delete_component/<int:comp_id>', methods=['POST'])
def delete_component(comp_id):
    if not session.get('is_admin'):
        return redirect('/admin/login')
    cursor.execute("DELETE FROM components WHERE id=%s", (comp_id,))
    db.commit()
    return redirect('/admin/components')

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect('/')

@app.route('/cart')
def cart():
    if 'user_id' not in session:
        session['user_id'] = 1
    
    cursor.execute(
        "SELECT components.id, components.name, components.category, components.socket, components.price, components.image "
        "FROM components JOIN cart ON components.id = cart.component_id WHERE cart.userid=%s",
        (session['user_id'],)
    )
    items = cursor.fetchall()
    total = sum(int(item[4]) for item in items)
    return render_template('cart.html', items=items, total=total)

@app.route('/recommend', methods=['GET', 'POST'])
def recommend():
    categories = ['CPU', 'GPU', 'Motherboard', 'RAM', 'Storage', 'PSU', 'Case']
    presets = {
        'gaming': {'GPU': 0.35, 'CPU': 0.25, 'Motherboard': 0.1, 'RAM': 0.1, 'Storage': 0.1, 'PSU': 0.05, 'Case': 0.05},
        'workstation': {'CPU': 0.35, 'GPU': 0.25, 'Motherboard': 0.1, 'RAM': 0.15, 'Storage': 0.1, 'PSU': 0.03, 'Case': 0.02},
        'office': {'CPU': 0.25, 'GPU': 0.1, 'Motherboard': 0.15, 'RAM': 0.2, 'Storage': 0.2, 'PSU': 0.05, 'Case': 0.05}
    }

    if request.method == 'POST':
        budget = int(request.form.get('budget', 30000))
        usecase = request.form.get('usecase', 'gaming')
        alloc = presets.get(usecase, presets['gaming'])

        build = []
        total = 0
        
        for cat in categories:
            pct = alloc.get(cat, 0.1)
            cat_budget = max(1, int(budget * pct))

            cursor.execute(
                "SELECT id, name, category, socket, price, image FROM components WHERE category=%s AND price <= %s ORDER BY price DESC LIMIT 1",
                (cat, cat_budget)
            )
            row = cursor.fetchone()
            
            if not row:
                cursor.execute("SELECT id, name, category, socket, price, image FROM components WHERE category=%s ORDER BY price ASC LIMIT 1", (cat,))
                row = cursor.fetchone()
            
            if row:
                build.append(row)
                total += int(row[4])

        saved = session.get('saved_builds', [])
        saved.append({'build': build, 'total': total, 'usecase': usecase})
        session['saved_builds'] = saved

        return render_template('saved_builds.html', saved_builds=saved)

    return render_template('dashboard.html')

@app.route('/saved_builds')
def view_saved_builds():
    saved = session.get('saved_builds', [])
    return render_template('saved_builds.html', saved_builds=saved)


if __name__ == '__main__':
    app.run(host='127.0.0.1',port=3000, debug=True)
