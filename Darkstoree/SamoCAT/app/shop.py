from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app.models import db, Product, Order, OrderItem

shop_bp = Blueprint('shop', __name__, url_prefix='/shop')

@shop_bp.route('/products')
def products():
    """Список товаров"""
    category = request.args.get('category')
    if category:
        products_list = Product.query.filter_by(category=category, available=True).all()
    else:
        products_list = Product.query.filter_by(available=True).all()
    
    categories = db.session.query(Product.category).distinct().all()
    return render_template('shop/products.html', products=products_list, categories=categories)

@shop_bp.route('/product/<int:product_id>')
def product_detail(product_id):
    """Детальная страница товара"""
    product = Product.query.get_or_404(product_id)
    return render_template('shop/product_detail.html', product=product)

@shop_bp.route('/cart')
@login_required
def cart():
    """Корзина (только для авторизованных пользователей, не гостей)"""
    if current_user.is_guest:
        flash('Гости не могут добавлять товары в корзину. Пожалуйста, зарегистрируйтесь', 'warning')
        return redirect(url_for('shop.products'))
    
    return render_template('shop/cart.html')

@shop_bp.route('/add-to-cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    """Добавить товар в корзину"""
    if current_user.is_guest:
        flash('Гости не могут добавлять товары в корзину. Пожалуйста, зарегистрируйтесь', 'warning')
        return redirect(url_for('shop.products'))
    
    product = Product.query.get_or_404(product_id)
    quantity = int(request.form.get('quantity', 1))
    
    if quantity < 1:
        quantity = 1
    
    # Проверяем, есть ли уже заказ в статусе "pending"
    order = Order.query.filter_by(user_id=current_user.id, status='pending').first()
    
    if not order:
        order = Order(user_id=current_user.id, status='pending')
        db.session.add(order)
        db.session.flush()
    
    # Проверяем, есть ли уже этот товар в заказе
    order_item = OrderItem.query.filter_by(order_id=order.id, product_id=product_id).first()
    
    if order_item:
        order_item.quantity += quantity
    else:
        order_item = OrderItem(order_id=order.id, product_id=product_id, quantity=quantity, price=product.price)
        db.session.add(order_item)
    
    # Обновляем общую стоимость заказа
    update_order_total(order)
    db.session.commit()
    
    flash(f'Товар "{product.name}" добавлен в корзину', 'success')
    return redirect(url_for('shop.products'))

@shop_bp.route('/order/<int:order_id>/checkout', methods=['POST'])
@login_required
def checkout(order_id):
    """Оформление заказа"""
    if current_user.is_guest:
        flash('Гости не могут оформлять заказы. Пожалуйста, зарегистрируйтесь', 'warning')
        return redirect(url_for('shop.products'))
    
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id:
        flash('Вы не можете оформить чужой заказ', 'danger')
        return redirect(url_for('main.index'))
    
    if not order.items:
        flash('Корзина пуста', 'warning')
        return redirect(url_for('shop.cart'))
    
    # Меняем статус на confirmed
    order.status = 'confirmed'
    db.session.commit()
    
    flash('Заказ успешно оформлен!', 'success')
    return redirect(url_for('main.dashboard'))

@shop_bp.route('/order/<int:order_id>/remove-item/<int:item_id>', methods=['POST'])
@login_required
def remove_from_cart(order_id, item_id):
    """Удалить товар из корзины"""
    order = Order.query.get_or_404(order_id)
    
    if order.user_id != current_user.id:
        flash('Ошибка доступа', 'danger')
        return redirect(url_for('main.index'))
    
    order_item = OrderItem.query.get_or_404(item_id)
    
    if order_item.order_id != order.id:
        flash('Ошибка', 'danger')
        return redirect(url_for('main.index'))
    
    db.session.delete(order_item)
    update_order_total(order)
    db.session.commit()
    
    flash('Товар удален из корзины', 'info')
    return redirect(url_for('shop.cart'))

@shop_bp.route('/orders')
@login_required
def orders():
    """Список заказов пользователя"""
    if current_user.is_guest:
        flash('Гости не могут просматривать заказы', 'warning')
        return redirect(url_for('shop.products'))
    
    orders_list = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template('shop/orders.html', orders=orders_list)

def update_order_total(order):
    """Обновить общую стоимость заказа"""
    total = sum(item.price * item.quantity for item in order.items)
    order.total_price = total
