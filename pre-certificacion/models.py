from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin

db = SQLAlchemy()

# Association table for participants (compatible with your MySQL schema)
class TripParticipant(db.Model):
    __tablename__ = 'trip_participants'
    participant_id = db.Column(db.Integer, primary_key=True)
    trip_id = db.Column(db.Integer, db.ForeignKey('trips.trip_id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)
    joined_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())


class User(db.Model, UserMixin):
    __tablename__ = 'users'
    user_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(100), nullable=False)
    last_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())

    # relationships
    owned_trips = db.relationship('Trip', backref='owner', lazy=True, foreign_keys='Trip.user_id')
    trips_joined = db.relationship('Trip', secondary='trip_participants', back_populates='participants')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    # Flask-Login expects an `id` attribute or get_id() method.
    # Our PK is `user_id`, so provide compatibility helpers.
    def get_id(self):
        # Flask-Login expects a string
        return str(self.user_id)

    @property
    def id(self):
        return self.user_id


class Trip(db.Model):
    __tablename__ = 'trips'
    trip_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'), nullable=False)  # owner
    destination = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.current_timestamp())

    participants = db.relationship('User', secondary='trip_participants', back_populates='trips_joined')
