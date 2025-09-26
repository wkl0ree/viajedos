import os
from flask import Flask, render_template, redirect, url_for, flash, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from forms import RegisterForm, LoginForm, TripForm
from models import db, User, Trip
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-secret-change-me'
# DATABASE_URL env var support (e.g. mysql://user:pw@host/db)
database_url = os.environ.get('DATABASE_URL')
if database_url:
    # If user provided a mysql:// URL without driver, ensure pymysql is used
    if database_url.startswith('mysql://'):
        database_url = database_url.replace('mysql://', 'mysql+pymysql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
else:
    # Ensure instance directory exists and use absolute path for sqlite DB
    basedir = os.path.abspath(os.path.dirname(__file__))
    instance_dir = os.path.join(basedir, 'instance')
    os.makedirs(instance_dir, exist_ok=True)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(instance_dir, 'tripbuddy.db')

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# init db and login
db.init_app(app)
login = LoginManager(app)
login.login_view = 'login'

# Ensure DB tables exist when the module is imported or the app is created.
# This helps when the app is run via an external entrypoint (server.py / WSGI)
try:
    with app.app_context():
        db.create_all()
except Exception as e:
    # Avoid crashing on import; log a warning so the developer can inspect the real error
    app.logger.warning('db.create_all() failed during app startup: %s', e)

@login.user_loader
def load_user(user_id):
    # Flask-Login passes user_id as a string; use primary key (user_id)
    try:
        return User.query.get(int(user_id))
    except Exception:
        return None

@app.route('/')
def index():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    return render_template('index.html')

@app.route('/register', methods=['GET','POST'])
def register():
    form = RegisterForm()
    if form.validate_on_submit():
        if User.query.filter_by(email=form.email.data).first():
            flash('El email ya está en uso.', 'danger')
        else:
            try:
                user = User(first_name=form.first_name.data, last_name=form.last_name.data, email=form.email.data)
                user.set_password(form.password.data)
                db.session.add(user)
                db.session.commit()
                flash('Registro exitoso. Por favor inicia sesión.', 'success')
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                flash('Error al crear el usuario: {}'.format(str(e)), 'danger')
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(email=form.email.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash(f'¡Bienvenido, {user.first_name}!', 'success')
            return redirect(url_for('dashboard'))
        flash('Credenciales inválidas.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    # owner is Trip.user_id; current_user primary key is user_id
    my_trips = Trip.query.filter_by(user_id=current_user.user_id).all()
    other_trips = Trip.query.filter(Trip.user_id != current_user.user_id).all()
    return render_template('dashboard.html', my_trips=my_trips, other_trips=other_trips)


@app.route('/travels')
@login_required
def travels():
    return redirect(url_for('dashboard'))


@app.route('/addtrip', methods=['GET','POST'])
@login_required
def addtrip_alias():
    return add_trip()

@app.route('/trip/add', methods=['GET','POST'])
@login_required
def add_trip():
    form = TripForm()
    if form.validate_on_submit():
        trip = Trip(destination=form.destination.data, description=form.description.data,
                    start_date=form.start_date.data, end_date=form.end_date.data, user_id=current_user.user_id)
        db.session.add(trip)
        db.session.commit()
        flash('Tu viaje se creó correctamente.', 'success')
        return redirect(url_for('dashboard'))
    return render_template('add_trip.html', form=form)

@app.route('/trip/<int:trip_id>')
@login_required
def trip_detail(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    joined_users = trip.participants
    return render_template('trip_detail.html', trip=trip, joined_users=joined_users)


@app.route('/view/<int:trip_id>')
@login_required
def view_job(trip_id):
    # Renderiza directamente la página de detalle del viaje (evita redirección)
    trip = Trip.query.get_or_404(trip_id)
    joined_users = trip.participants
    return render_template('trip_detail.html', trip=trip, joined_users=joined_users)

@app.route('/trip/<int:trip_id>/join')
@login_required
def join_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    # owner cannot join their own trip
    if trip.user_id == current_user.user_id:
        flash('No puedes unirte a un viaje que creaste tú mismo.', 'warning')
    else:
        if current_user not in trip.participants:
            trip.participants.append(current_user)
            db.session.commit()
            flash('Te has unido al viaje. ¡Disfruta!', 'success')
    return redirect(url_for('dashboard'))

@app.route('/trip/<int:trip_id>/cancel')
@login_required
def cancel_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    # if owner tries to cancel, instruct to use delete
    if trip.user_id == current_user.user_id:
        flash("Si quieres borrar este viaje, usa el enlace 'Eliminar' que aparece en tu tablero.", 'info')
    else:
        if current_user in trip.participants:
            trip.participants.remove(current_user)
            db.session.commit()
            flash('Te has retirado del viaje.', 'info')
    return redirect(url_for('dashboard'))


@app.route('/trip/<int:trip_id>/delete')
@login_required
def delete_trip(trip_id):
    trip = Trip.query.get_or_404(trip_id)
    if trip.user_id != current_user.user_id:
        flash('No tienes permiso para eliminar este viaje.', 'danger')
        return redirect(url_for('dashboard'))
    db.session.delete(trip)
    db.session.commit()
    flash('Plan de viaje eliminado.', 'info')
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
