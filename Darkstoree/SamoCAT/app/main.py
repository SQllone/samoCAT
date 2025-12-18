from flask import Blueprint, render_template
from flask_login import current_user

main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Главная страница"""
    return render_template('index.html')

@main_bp.route('/dashboard')
def dashboard():
    """Личный кабинет"""
    return render_template('dashboard.html')

@main_bp.route('/about')
def about():
    """О компании"""
    return render_template('about.html')
