# import os
# import glob
# import numpy as np
# import shutil  # For faster file operations
# from datetime import datetime
# from flask import (
#     Flask, render_template, request,
#     redirect, url_for, flash, session
# )
# from tensorflow.keras.models import load_model
# from tensorflow.keras.utils import load_img, img_to_array
# from werkzeug.utils import secure_filename
# from flask_mysqldb import MySQL
# from flask_bcrypt import Bcrypt
# import MySQLdb.cursors
# #import warnings
# #from sklearn.metrics import confusion_matrix
# import time
# from flask_wtf.csrf import CSRFProtect  # Added for CSRF protection
# from dotenv import load_dotenv
# load_dotenv()

# # ── Configuration ──
# app = Flask(__name__)

# # Security: Enforce secret key requirement
# if not (secret_key := os.getenv('FLASK_SECRET_KEY')):
#     raise ValueError("FLASK_SECRET_KEY must be set in environment")
# app.secret_key = secret_key

# # MySQL Configuration (changed default empty password)
# app.config.update({
#     'MYSQL_HOST': 'localhost',
#     'MYSQL_USER': 'root',
#     'MYSQL_PASSWORD': '',
#     # 'MYSQL_PASSWORD': os.getenv('MYSQL_PASSWORD', 'secure_password'),  # Set in production
#     'MYSQL_DB': 'colab',
#     'UPLOAD_FOLDER': os.path.join('static', 'uploads'),
#     'MAX_CONTENT_LENGTH': 16 * 1024 * 1024  # 16MB max upload
# })

# # Initialize CSRF protection
# csrf = CSRFProtect(app)

# # Ensure upload folder exists
# os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# mysql = MySQL(app)
# bcrypt = Bcrypt(app)

# # ── Model discovery & preloading ──
# MODEL_DIR = 'models'
# model_files = {os.path.basename(p): p for p in glob.glob(f"{MODEL_DIR}/*.h5")}
# _loaded_models = {name: load_model(path, compile=False) for name, path in model_files.items()}  # Preloaded at startup

# def get_model(name):
#     """Get preloaded model by name."""
#     if name not in model_files:
#         raise ValueError(f"Invalid model name: {name}")
#     return _loaded_models[name]

    

# # ── Helpers ──
# def is_logged_in():
#     return 'user_id' in session

# def allowed_file(filename):
#     return (
#         filename and
#         '.' in filename and
#         filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}
#     )

# def preprocess_image(image_path, target_size=(128, 128)):
#     img = load_img(image_path, target_size=target_size)
#     arr = img_to_array(img) / 255.0
#     return np.expand_dims(arr, axis=0)

# def get_user_data(user_id):
#     cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#     try:
#         cursor.execute(
#             "SELECT nama, email, username, foto FROM users WHERE user_id = %s",
#             (user_id,)
#         )
#         return cursor.fetchone()
#     except Exception as e:
#         app.logger.error(f"Error retrieving user data: {e}")
#         return None
#     finally:
#         cursor.close()

# # ── Context processors & middleware ──
# @app.context_processor
# def inject_user_and_time():
#     user = get_user_data(session['user_id']) if is_logged_in() else None
#     return {'user': user, 'current_year': datetime.now().year}

# @app.after_request
# def add_no_cache(response):
#     response.headers.update({
#         'Cache-Control': 'no-store',
#         'Pragma': 'no-cache',
#         'Expires': '0'
#     })
#     return response

# # ── Routes ──
# @app.route('/')
# def main():
#     return render_template('login.html')

# @app.route('/register', methods=['GET', 'POST'])
# def register():
#     if request.method == 'POST':
#         nama = request.form['nama']
#         email = request.form['email']
#         username = request.form['username']
#         password = request.form['password']
        
#         # Enforce stronger password requirements
#         if len(password) < 8 or not any(c.isdigit() for c in password) or not any(c.isalpha() for c in password):
#             flash("Password minimal 8 karakter dengan kombinasi huruf dan angka!", "danger")
#             return redirect(url_for('register'))
            
#         hashed = bcrypt.generate_password_hash(password).decode()
#         try:
#             cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#             cursor.execute(
#                 "SELECT 1 FROM users WHERE email=%s OR username=%s",
#                 (email, username)
#             )
#             if cursor.fetchone():
#                 flash("Email atau Username sudah terdaftar!", "danger")
#                 return redirect(url_for('register'))
#             cursor.execute(
#                 "INSERT INTO users (nama,email,username,password) VALUES(%s,%s,%s,%s)",
#                 (nama, email, username, hashed)
#             )
#             mysql.connection.commit()
#             flash("Registrasi Berhasil, Silahkan Masuk!", "success")
#             return redirect(url_for('login'))
#         except MySQLdb.MySQLError as e:
#             flash(f"Database Error: {e}", "danger")
#             return redirect(url_for('register'))
#         finally:
#             cursor.close()
#     return render_template('register.html')

# # Rate limit settings
# MAX_LOGIN_ATTEMPTS = 5
# LOCKOUT_TIME = 300  # 5 minutes

# @app.route('/login', methods=['GET', 'POST'])
# def login():
#     if 'login_attempts' not in session:
#         session['login_attempts'] = {'count': 0, 'timestamp': time.time()}
    
#     if request.method == 'POST':
#         # Rate limiting check
#         if session['login_attempts']['count'] >= MAX_LOGIN_ATTEMPTS:
#             if time.time() - session['login_attempts']['timestamp'] < LOCKOUT_TIME:
#                 flash("Terlalu banyak percobaan. Silahkan coba lagi nanti.", "danger")
#                 return redirect(url_for('login'))
#             else:
#                 # Reset after lockout period
#                 session['login_attempts'] = {'count': 0, 'timestamp': time.time()}

#         identifier = request.form.get('identifier', '').strip()
#         password = request.form.get('password', '').strip()
        
#         # Input validation
#         if not identifier or not password:
#             session['login_attempts']['count'] += 1
#             session.modified = True
#             flash("Email/Username dan Password wajib diisi!", "danger")
#             return redirect(url_for('login'))

#         try:
#             cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#             cursor.execute(
#                 "SELECT * FROM users WHERE email=%s OR username=%s",
#                 (identifier, identifier)
#             )
#             user = cursor.fetchone()
#             cursor.close()

#             # Authentication check
#             if not user:
#                 session['login_attempts']['count'] += 1
#                 session.modified = True
#                 flash("Email/Username salah!", "danger")
#                 return redirect(url_for('login'))

#             if not bcrypt.check_password_hash(user['password'], password):
#                 session['login_attempts']['count'] += 1
#                 session.modified = True
#                 flash("Password salah!", "danger")
#                 return redirect(url_for('login'))

#             # Successful login
#             session.pop('login_attempts', None)
#             session.update({
#                 'user_id': user['user_id'],
#                 'username': user['username'],
#                 'nama': user['nama'],
#                 'email': user['email']
#             })
#             flash("Login Berhasil!", "success")
#             return redirect(url_for('index'))

#         except Exception as e:
#             app.logger.error(f"Login error: {e}")
#             flash("Terjadi kesalahan saat login", "danger")
#             return redirect(url_for('login'))

#     # Reset attempts on GET request
#     session.pop('login_attempts', None)
#     return render_template('login.html')

# @app.route('/logout')
# def logout():
#     session.clear()
#     flash("Anda Telah Keluar!", "info")
#     return redirect(url_for('main'))

# @app.route('/index')
# def index():
#     if not is_logged_in():
#         flash("Silahkan Masuk!", "warning")
#         return redirect(url_for('main'))
#     return render_template('index.html', active_page='index')

# @app.route('/deteksi', methods=['GET', 'POST'])
# def deteksi():
#     if not is_logged_in():
#         flash("Silahkan Masuk!", "warning")
#         return redirect(url_for('main'))
    
#     if request.method == 'GET':
#         data = {k: session.pop(k, None) for k in (
#             'result', 'result_image_path',
#             'confidence_score_normal', 'confidence_score_gingivitis', 'selected_model'
#         )}
#         return render_template(
#             'deteksi.html',
#             active_page='deteksi',
#             model_names=list(model_files.keys()),
#             **data
#         )
    
#     file = request.files.get('file')
#     if not (file and allowed_file(file.filename)):
#         flash("File Tidak Didukung atau Tidak Ditemukan!", "danger")
#         return redirect(url_for('deteksi'))
    
#     filename = secure_filename(file.filename)
#     file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    
#     try:
#         # Save uploaded file
#         file.save(file_path)
        
#         # Process image and get prediction
#         selected = request.form.get('model_name')
#         model = get_model(selected)
#         arr = preprocess_image(file_path)
#         pred = model.predict(arr)
        
#         # Process results
#         cn, cg = float(pred[0][1]), float(pred[0][0])
#         result = 'Gingivitis' if cg > cn else 'Normal'
        
#         # Copy file to result path
#         out_name = f"result_{filename}"
#         out_path = os.path.join(app.config['UPLOAD_FOLDER'], out_name)
#         shutil.copy2(file_path, out_path)  # Direct file copy
        
#         # Only show success message after all operations complete
#         session.update({
#             'result': result,
#             'result_image_path': f"uploads/{out_name}",
#             'confidence_score_normal': cn,
#             'confidence_score_gingivitis': cg,
#             'selected_model': selected
#         })
        
#         # Success message only after all operations complete
#         flash("Deteksi Berhasil!", "success")
    
#     except Exception as e:
#         app.logger.error(f"Deteksi error: {e}")
#         # Clear partial results if error occurred
#         for key in ['result', 'result_image_path', 'confidence_score_normal', 'confidence_score_gingivitis', 'selected_model']:
#             session.pop(key, None)
#         flash("Terjadi kesalahan saat memproses gambar.", "danger")
    
#     return redirect(url_for('deteksi'))

# @app.route('/informasi')
# def informasi():
#     if not is_logged_in():
#         flash("Silahkan Masuk!", "warning")
#         return redirect(url_for('main'))
#     return render_template('informasi.html', active_page='informasi')

# @app.route('/profil', methods=['GET', 'POST'])
# def profil():
#     if not is_logged_in():
#         flash("Silahkan Masuk!", "warning")
#         return redirect(url_for('main'))
#     user_id = session['user_id']
#     if request.method == 'POST':
#         nama = request.form.get('nama')
#         email = request.form.get('email')
#         username = request.form.get('username')
#         password = request.form.get('password')
#         file = request.files.get('file')
#         update_query = "UPDATE users SET nama=%s, email=%s, username=%s"
#         params = [nama, email, username]
#         if password:
#             hashed = bcrypt.generate_password_hash(password).decode()
#             update_query += ", password=%s"
#             params.append(hashed)
#         if file and allowed_file(file.filename):
#             fn = secure_filename(file.filename)
#             fp = os.path.join(app.config['UPLOAD_FOLDER'], fn)
#             file.save(fp)
#             update_query += ", foto=%s"
#             params.append(f"uploads/{fn}")
#         try:
#             cursor = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
#             cursor.execute(update_query + " WHERE user_id=%s", params + [user_id])
#             mysql.connection.commit()
#             session.update({'nama': nama, 'email': email, 'username': username})
#             if file:
#                 session['foto'] = f"uploads/{fn}"
#             flash("Profil Berhasil Diperbarui!", "success")
#             return redirect(url_for('profil'))
#         except MySQLdb.MySQLError as e:
#             flash(f"Database Error: {e}", "danger")
#             return redirect(url_for('profil'))
#         finally:
#             cursor.close()
#     user = get_user_data(user_id)
#     return render_template('profil.html', user=user)

# @app.route('/test-db')
# def test_db():
#     try:
#         cur = mysql.connection.cursor()
#         cur.execute("SELECT 1")
#         return "MySQL Connected!"
#     except Exception as e:
#         return f"Error: {e}"

# if __name__ == '__main__':
#     app.run(debug=True)  # Disabled debug mode for production



import os
import glob
import numpy as np
import shutil
from datetime import datetime

from flask import (
    Flask, render_template, request,
    redirect, url_for, flash, session
)

from keras.models import load_model
from keras.utils import load_img, img_to_array

from werkzeug.utils import secure_filename

import psycopg2
import psycopg2.extras

from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from dotenv import load_dotenv

# ─────────────────────────────
# Load ENV
# ─────────────────────────────
load_dotenv()

# ─────────────────────────────
# App Configuration
# ─────────────────────────────
app = Flask(__name__)

if not (secret_key := os.getenv('FLASK_SECRET_KEY')):
    raise ValueError("FLASK_SECRET_KEY must be set in environment")

app.secret_key = secret_key

app.config.update({
    'POSTGRES_HOST': os.getenv('POSTGRES_HOST', 'localhost'),
    'POSTGRES_PORT': int(os.getenv('POSTGRES_PORT', 5432)),
    'POSTGRES_USER': os.getenv('POSTGRES_USER', 'postgres'),
    'POSTGRES_PASSWORD': os.getenv('POSTGRES_PASSWORD', ''),
    'POSTGRES_DB': os.getenv('POSTGRES_DB', 'colab'),
    'UPLOAD_FOLDER': os.path.join('static', 'uploads'),
    'MAX_CONTENT_LENGTH': 16 * 1024 * 1024
})

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

csrf = CSRFProtect(app)
bcrypt = Bcrypt(app)

# ─────────────────────────────
# Database Helper
# ─────────────────────────────
def get_db_connection():
    return psycopg2.connect(
        host=app.config['POSTGRES_HOST'],
        port=app.config['POSTGRES_PORT'],
        user=app.config['POSTGRES_USER'],
        password=app.config['POSTGRES_PASSWORD'],
        dbname=app.config['POSTGRES_DB']
    )

# ─────────────────────────────
# Model Discovery & Safe Loading
# ─────────────────────────────
MODEL_DIR = 'models'
model_files = {
    os.path.basename(p): p
    for p in glob.glob(f"{MODEL_DIR}/*.h5")
}

_loaded_models = {}

for name, path in model_files.items():
    try:
        print(f"Loading model: {name}")
        _loaded_models[name] = load_model(path, compile=False)
    except Exception as e:
        print(f"❌ Gagal load {name}: {e}")

def get_model(name):
    if name not in _loaded_models:
        raise ValueError("Model tidak tersedia atau rusak")
    return _loaded_models[name]

# ─────────────────────────────
# Helpers
# ─────────────────────────────
def is_logged_in():
    return 'user_id' in session

def allowed_file(filename):
    return (
        filename and
        '.' in filename and
        filename.rsplit('.', 1)[1].lower() in {'png', 'jpg', 'jpeg', 'gif'}
    )

def preprocess_image(image_path, target_size=(128, 128)):
    img = load_img(image_path, target_size=target_size)
    arr = img_to_array(img) / 255.0
    return np.expand_dims(arr, axis=0)

def get_user_data(user_id):
    try:
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)
        cur.execute(
            "SELECT nama, email, username, foto FROM users WHERE user_id = %s",
            (user_id,)
        )
        user = cur.fetchone()
        cur.close()
        conn.close()
        return user
    except Exception as e:
        app.logger.error(f"User fetch error: {e}")
        return None

# ─────────────────────────────
# Context Processor & Middleware
# ─────────────────────────────
@app.context_processor
def inject_user_and_time():
    user = get_user_data(session['user_id']) if is_logged_in() else None
    return {
        'user': user,
        'current_year': datetime.now().year
    }

@app.after_request
def add_no_cache(response):
    response.headers.update({
        'Cache-Control': 'no-store',
        'Pragma': 'no-cache',
        'Expires': '0'
    })
    return response

# ─────────────────────────────
# Routes
# ─────────────────────────────
@app.route('/')
def main():
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash("Anda Telah Keluar!", "info")
    return redirect(url_for('main'))

@app.route('/index')
def index():
    if not is_logged_in():
        flash("Silahkan Masuk!", "warning")
        return redirect(url_for('main'))
    return render_template('index.html', active_page='index')

@app.route('/deteksi', methods=['GET', 'POST'])
def deteksi():
    if not is_logged_in():
        flash("Silahkan Masuk!", "warning")
        return redirect(url_for('main'))

    # =========================
    # GET
    # =========================
    if request.method == 'GET':
        data = {k: session.pop(k, None) for k in (
            'result',
            'result_image_path',
            'confidence_score_normal',
            'confidence_score_gingivitis',
            'confidence_score_caries',
            'selected_model'
        )}

        return render_template(
            'deteksi.html',
            active_page='deteksi',
            model_names=list(_loaded_models.keys()),
            **data
        )

    # =========================
    # POST
    # =========================
    file = request.files.get('file')

    if not (file and allowed_file(file.filename)):
        flash("File Tidak Didukung atau Tidak Ditemukan!", "danger")
        return redirect(url_for('deteksi'))

    filename = secure_filename(file.filename)
    file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)

    try:
        # Simpan file
        file.save(file_path)

        # Ambil model
        selected = request.form.get('model_name')
        model = get_model(selected)

        # Preprocess & predict
        arr = preprocess_image(file_path)
        pred = model.predict(arr)

        print("PREDICTION OUTPUT:", pred)

        # =========================
        # 3 KELAS: [Caries, Gingivitis, Normal]
        # =========================
        cc = float(pred[0][0])  # Caries
        cg = float(pred[0][1])  # Gingivitis
        cn = float(pred[0][2])  # Normal

        scores = {
            'Caries': cc,
            'Gingivitis': cg,
            'Normal': cn
        }

        result = max(scores, key=scores.get)

        # Simpan hasil gambar
        out_name = f"result_{filename}"
        out_path = os.path.join(app.config['UPLOAD_FOLDER'], out_name)
        shutil.copy2(file_path, out_path)

        # Simpan ke session
        session.update({
            'result': result,
            'result_image_path': f"uploads/{out_name}",
            'confidence_score_caries': cc * 100,
            'confidence_score_gingivitis': cg * 100,
            'confidence_score_normal': cn * 100,
            'selected_model': selected
        })

        flash("Deteksi Berhasil!", "success")

    except Exception as e:
        app.logger.error(f"Deteksi error: {e}")

        for key in [
            'result',
            'result_image_path',
            'confidence_score_normal',
            'confidence_score_gingivitis',
            'confidence_score_caries',
            'selected_model'
        ]:
            session.pop(key, None)

        flash("Terjadi kesalahan saat memproses gambar.", "danger")

    return redirect(url_for('deteksi'))


@app.route('/informasi')
def informasi():
    if not is_logged_in():
        flash("Silahkan Masuk!", "warning")
        return redirect(url_for('main'))
    return render_template('informasi.html', active_page='informasi')

# ─────────────────────────────
# Run App
# ─────────────────────────────
if __name__ == '__main__':
    app.run(debug=True)
