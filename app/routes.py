from datetime import datetime
from flask import Blueprint, request, jsonify

from . import db
from .models import User, StudentProfile, Course, Reservation
from .utils import is_valid_session_time, can_book, can_cancel

bp = Blueprint('api', __name__)


def seed_courses():
    if Course.query.count() == 0:
        db.session.add(Course(name='Rowing', capacity=13))
        db.session.add(Course(name='Canoe', capacity=5))
        db.session.commit()


@bp.before_app_request
def before_app_request():
    seed_courses()


@bp.route('/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    phone = data.get('phone')
    if User.query.filter_by(phone=phone).first():
        return jsonify({'error': 'User already exists'}), 400

    user = User(phone=phone, password_hash=User.generate_hash(data['password']))
    db.session.add(user)
    db.session.flush()

    course = Course.query.filter_by(name=data['course']).first()
    if not course:
        return jsonify({'error': 'Course not found'}), 404

    profile = StudentProfile(
        user_id=user.id,
        first_name=data['first_name'],
        last_name=data['last_name'],
        date_of_birth=datetime.strptime(data['date_of_birth'], '%Y-%m-%d').date(),
        phone=phone,
        course_id=course.id,
        has_experience=data.get('has_experience', False),
        package_type=data['package_type'],
        remaining_sessions=8 if data['package_type'] == '8-session' else None,
    )
    db.session.add(profile)
    db.session.commit()
    return jsonify({'message': 'Registration successful'}), 201


@bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    phone = data.get('phone')
    password = data.get('password')
    user = User.query.filter_by(phone=phone).first()
    if not user:
        return jsonify({'error': 'No account found. Please register'}), 404
    if not User.verify_hash(password, user.password_hash):
        return jsonify({'error': 'Invalid credentials'}), 401
    return jsonify({'message': 'Login successful'}), 200


@bp.route('/courses', methods=['GET'])
def list_courses():
    courses = Course.query.all()
    return jsonify([{'id': c.id, 'name': c.name, 'capacity': c.capacity} for c in courses])


@bp.route('/reservations', methods=['POST'])
def create_reservation():
    data = request.get_json() or {}
    phone = data.get('phone')
    user = User.query.filter_by(phone=phone).first()
    if not user:
        return jsonify({'error': 'User not found'}), 404

    start_time = datetime.fromisoformat(data['start_time'])
    if not is_valid_session_time(start_time):
        return jsonify({'error': 'Invalid session time'}), 400
    if not can_book(start_time):
        return jsonify({'error': 'Reservation not allowed at this time'}), 400

    course = Course.query.get(data['course_id'])
    if not course:
        return jsonify({'error': 'Course not found'}), 404

    existing = Reservation.query.filter_by(course_id=course.id, start_time=start_time, cancelled=False).count()
    if existing >= course.capacity:
        return jsonify({'error': 'Class is full'}), 400

    profile = user.profile
    if profile.package_type == '8-session':
        if not profile.remaining_sessions or profile.remaining_sessions <= 0:
            return jsonify({'error': 'No sessions remaining'}), 400
        profile.remaining_sessions -= 1
    profile.sessions_completed += 1

    reservation = Reservation(user_id=user.id, course_id=course.id, start_time=start_time)
    db.session.add(reservation)
    db.session.commit()
    return jsonify({'message': 'Reservation created', 'reservation_id': reservation.id}), 201


@bp.route('/reservations/<int:res_id>', methods=['DELETE'])
def cancel_reservation(res_id: int):
    reservation = Reservation.query.get_or_404(res_id)
    if reservation.cancelled:
        return jsonify({'error': 'Already cancelled'}), 400
    if not can_cancel(reservation.start_time):
        return jsonify({'error': 'Too late to cancel'}), 400

    reservation.cancelled = True
    profile = reservation.user.profile
    if profile.package_type == '8-session':
        profile.remaining_sessions = (profile.remaining_sessions or 0) + 1
    db.session.commit()
    return jsonify({'message': 'Reservation cancelled'}), 200
