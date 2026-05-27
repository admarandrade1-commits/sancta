from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, Product, Category, Order, OrderItem, User

import os

app = Flask(__name__)
app.secret_key = 'sancta_secret_2026'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///sancta.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.route('/')
def index():
    featured   = Product.query.filter_by(featured=True).limit(6).all()
    categories = Category.query.all()
    return render_template('index.html', featured=featured, categories=categories)

@app.route('/produtos')
def products():
    cat_id  = request.args.get('categoria', type=int)
    search  = request.args.get('q', '')
    query   = Product.query
    if cat_id:
        query = query.filter_by(category_id=cat_id)
    if search:
        query = query.filter(Product.name.ilike(f'%{search}%'))
    products   = query.all()
    categories = Category.query.all()
    return render_template('products.html', products=products, categories=categories,
                           active_cat=cat_id, search=search)

@app.route('/produto/<int:id>')
def product_detail(id):
    product = Product.query.get_or_404(id)
    related = Product.query.filter_by(category_id=product.category_id)\
                           .filter(Product.id != id).limit(3).all()
    return render_template('product_detail.html', product=product, related=related)

@app.route('/carrinho')
def cart():
    cart_items = session.get('cart', {})
    items, total = [], 0
    for pid, qty in cart_items.items():
        p = Product.query.get(int(pid))
        if p:
            subtotal = p.price * qty
            items.append({'product': p, 'qty': qty, 'subtotal': subtotal})
            total += subtotal
    return render_template('cart.html', items=items, total=total)

@app.route('/carrinho/adicionar/<int:id>', methods=['POST'])
def add_to_cart(id):
    product = Product.query.get_or_404(id)
    cart    = session.get('cart', {})
    key     = str(id)
    cart[key] = cart.get(key, 0) + 1
    session['cart'] = cart
    return redirect(request.referrer or url_for('products'))

@app.route('/carrinho/remover/<int:id>')
def remove_from_cart(id):
    cart = session.get('cart', {})
    cart.pop(str(id), None)
    session['cart'] = cart
    return redirect(url_for('cart'))

@app.route('/finalizar', methods=['GET', 'POST'])
def checkout():
    if request.method == 'POST':
        cart_items = session.get('cart', {})
        if not cart_items:
            return redirect(url_for('cart'))
        order = Order(
            name    = request.form['name'],
            email   = request.form['email'],
            phone   = request.form.get('phone', ''),
            address = request.form['address'],
        )
        db.session.add(order)
        db.session.flush()
        for pid, qty in cart_items.items():
            p = Product.query.get(int(pid))
            if p:
                db.session.add(OrderItem(
                    order_id=order.id, product_id=p.id,
                    quantity=qty, unit_price=p.price
                ))
                p.stock = max(0, p.stock - qty)
        db.session.commit()
        session.pop('cart', None)
        return render_template('order_success.html', order=order)
    return render_template('checkout.html')

@app.route('/api/produtos')
def api_products():
    q = request.args.get('q', '')
    products = Product.query.filter(Product.name.ilike(f'%{q}%')).limit(10).all()
    return jsonify([{
        'id': p.id, 'name': p.name,
        'price': p.price, 'stock': p.stock,
        'category': p.category.name if p.category else ''
    } for p in products])

def seed_db():
    if Category.query.count() > 0:
        return
    categories = [
        Category(name='Imaginária Religiosa',   icon='🕌'),
        Category(name='Orfebraria Litúrgica',   icon='🏆'),
        Category(name='Ornamentos Sacerdotais', icon='👘'),
        Category(name='Consumíveis Litúrgicos', icon='🕯️'),
        Category(name='Presentes Religiosos',   icon='📿'),
        Category(name='Tienda Cofrade',         icon='✝️'),
    ]
    for c in categories: db.session.add(c)
    db.session.flush()
    products = [
        Product(name='Cálice Dourado Litúrgico', price=185.00, stock=12,
                description='Cálice em latão banhado a ouro. Altura 25 cm.',
                category_id=2, featured=True, emoji='🏆'),
        Product(name='Imagem de Nossa Senhora', price=320.00, stock=5,
                description='Imagem em pasta de madeira pintada à mão. 40 cm.',
                category_id=1, featured=True, emoji='🕌'),
        Product(name='Rosário em Prata', price=22.50, stock=50,
                description='Rosário em prata 925 com medalha da Virgem.',
                category_id=5, featured=True, emoji='📿'),
        Product(name='Velas de Procissão a Pilhas (2 un.)', price=50.00, stock=30,
                description='Velas LED para procissões. 4,3 x 60 cm.',
                category_id=4, featured=True, emoji='🕯️'),
        Product(name='Incenso Três Reis 500g', price=22.00, old_price=26.00, stock=40,
                description='Incenso aromático para Igreja. 500 gr.',
                category_id=4, featured=True, emoji='🌿'),
        Product(name='Escapulário Virgem do Carmo', price=3.00, stock=100,
                description='Escapulário em tecido 4,5 x 3,9 cm.',
                category_id=5, featured=True, emoji='🎗️'),
        Product(name='Casula Verde Litúrgica', price=145.00, stock=8,
                description='Casula sacerdotal em brocado verde.',
                category_id=3, featured=False, emoji='👘'),
        Product(name='Candelabro de Altar (par)', price=395.00, stock=6,
                description='Candelabros de chão para altar de Igreja.',
                category_id=2, featured=False, emoji='🕍'),
    ]
    for p in products: db.session.add(p)
    db.session.commit()
    print('Base de dados populada!')


@app.route('/quienes-somos')
def quienes_somos():
    return render_template('quienes_somos.html')

@app.route('/envios-pagos')
def envios():
    return render_template('envios.html')

@app.route('/privacidad')
def privacidad():
    return render_template('privacidad.html')

@app.route('/contacto')
def contacto():
    return render_template('contacto.html')


@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        name     = request.form['name']
        email    = request.form['email']
        password = request.form['password']
        if User.query.filter_by(email=email).first():
            flash('Email já registado!', 'error')
            return redirect(url_for('registro'))
        user = User(name=name, email=email,
                    password=generate_password_hash(password))
        db.session.add(user)
        db.session.commit()
        session['user_id']   = user.id
        session['user_name'] = user.name
        flash('Registo efetuado com sucesso!', 'success')
        return redirect(url_for('index'))
    return render_template('registro.html')

@app.route('/login', methods=['POST'])
def login():
    email    = request.form['email']
    password = request.form['password']
    user     = User.query.filter_by(email=email).first()
    if user and check_password_hash(user.password, password):
        session['user_id']   = user.id
        session['user_name'] = user.name
        flash('Bem-vindo, ' + user.name + '!', 'success')
    else:
        flash('Email ou password incorretos!', 'error')
    return redirect(request.referrer or url_for('index'))

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    session.pop('user_name', None)
    return redirect(url_for('index'))


@app.route('/novedades')
def novedades():
    products = Product.query.order_by(Product.id.desc()).limit(20).all()
    return render_template('novedades.html', products=products)


# ── ADMIN ──────────────────────────────────────────────────────────────────
ADMIN_PASSWORD = 'sancta2026'

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('is_admin'):
            return redirect('/admin/login')
        return f(*args, **kwargs)
    return decorated

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        if request.form.get('password') == ADMIN_PASSWORD:
            session['is_admin'] = True
            return redirect('/admin')
        return render_template('admin_login.html', error='Password incorreta!')
    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('is_admin', None)
    return redirect('/')

@app.route('/admin')
@admin_required
def admin():
    tab = request.args.get('tab', 'products')
    total_products = Product.query.count()
    total_orders = Order.query.count()
    total_users = User.query.count()
    orders = Order.query.all()
    total_revenue = sum(o.total for o in orders)
    return render_template('admin.html',
        tab=tab,
        products=Product.query.all(),
        orders=orders,
        users=User.query.all(),
        categories=Category.query.all(),
        total_products=total_products,
        total_orders=total_orders,
        total_users=total_users,
        total_revenue='%.2f' % total_revenue
    )

@app.route('/admin/produto/novo', methods=['GET', 'POST'])
@admin_required
def admin_novo_produto():
    if request.method == 'POST':
        p = Product(
            name=request.form['name'],
            price=float(request.form['price']),
            old_price=float(request.form['old_price']) if request.form['old_price'] else None,
            stock=int(request.form['stock']),
            description=request.form['description'],
            image_url=request.form['image_url'] or None,
            emoji=request.form['emoji'],
            category_id=int(request.form['category_id']),
            featured=request.form['featured'] == '1'
        )
        db.session.add(p)
        db.session.commit()
        return redirect('/admin?tab=products')
    return render_template('admin_produto.html', product=None, categories=Category.query.all())

@app.route('/admin/produto/<int:id>/editar', methods=['GET', 'POST'])
@admin_required
def admin_editar_produto(id):
    p = Product.query.get_or_404(id)
    if request.method == 'POST':
        p.name = request.form['name']
        p.price = float(request.form['price'])
        p.old_price = float(request.form['old_price']) if request.form['old_price'] else None
        p.stock = int(request.form['stock'])
        p.description = request.form['description']
        p.image_url = request.form['image_url'] or None
        p.emoji = request.form['emoji']
        p.category_id = int(request.form['category_id'])
        p.featured = request.form['featured'] == '1'
        db.session.commit()
        return redirect('/admin?tab=products')
    return render_template('admin_produto.html', product=p, categories=Category.query.all())

@app.route('/admin/produto/<int:id>/apagar')
@admin_required
def admin_apagar_produto(id):
    p = Product.query.get_or_404(id)
    db.session.delete(p)
    db.session.commit()
    return redirect('/admin?tab=products')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        seed_db()
    import os
    app.run(debug=False, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
