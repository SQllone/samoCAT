from flask import Flask
from flask_login import LoginManager
from config import Config
from app.models import db, User

def create_app(config_class=Config):
    """Фабрика для создания приложения Flask"""
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Инициализация расширений
    db.init_app(app)
    
    # Инициализация Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Пожалуйста, войдите в систему'
    
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Создание таблиц в контексте приложения
    with app.app_context():
        db.create_all()
        create_default_data()
    
    # Регистрация blueprints
    from app.auth import auth_bp
    from app.main import main_bp
    from app.shop import shop_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(shop_bp)
    
    return app

def create_default_data():
    """Создание данных по умолчанию"""
    # Проверяем, есть ли уже гостевая учетка
    guest = User.query.filter_by(username='guest').first()
    if not guest:
        guest = User(
            username='guest',
            email='guest@samocat.local',
            is_guest=True
        )
        guest.set_password('guest')
        db.session.add(guest)
        db.session.commit()
    
    # Добавляем товары
    from app.models import Product
    if Product.query.count() == 0:
        products = [
            Product(name='Книга "Python для начинающих"', category='books', price=499, 
                   description='Отличная книга для изучения Python'),
            Product(name='USB кабель', category='electronics', price=99, 
                   description='Качественный USB кабель Type-C'),
            Product(name='Наушники', category='electronics', price=1299, 
                   description='Беспроводные наушники с хорошим звуком'),
            Product(name='Книга "Web разработка с Flask"', category='books', price=599, 
                   description='Полное руководство по Flask'),
            Product(name='Клавиатура механическая', category='electronics', price=2499, 
                   description='Механическая клавиатура для программистов'),
            Product(name='Монитор 24"', category='electronics', price=8999, 
                   description='IPS монитор Full HD'),
        ]
        for product in products:
            db.session.add(product)
        db.session.commit()
