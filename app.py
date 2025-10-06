from flask import Flask,render_template, request,redirect,flash,session, jsonify
from sqlalchemy.dialects.mysql import DECIMAL
from flask_sqlalchemy import SQLAlchemy
import pymysql
from werkzeug.security import generate_password_hash,check_password_hash
pymysql.install_as_MySQLdb()
from datetime import datetime

app =Flask(__name__)

app.secret_key = 'the random string'

app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql://root:Harsh%402004%40@localhost/furniture'
db = SQLAlchemy(app)

class Registration(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    name = db.Column(db.String,nullable=False)
    email = db.Column(db.String,nullable=False)
    password = db.Column(db.String, nullable=False)

class Contacts(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    first_name = db.Column(db.String,nullable=False)
    last_name = db.Column(db.String,nullable=False)
    email = db.Column(db.String,nullable=False)
    message = db.Column(db.String,nullable=False)

class Products(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    title = db.Column(db.String,nullable=False)
    price = db.Column(db.Float,nullable=False)
    img = db.Column(db.String,nullable=False)

class Cart(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('registration.id'),nullable=False)
    product_id = db.Column(db.Integer,db.ForeignKey('products.id'),nullable=False)
    quantity = db.Column(db.Integer,nullable=False,default=1)
    total = db.Column(db.Float,nullable=False)

    user =db.relationship('Registration',backref='cart_items')
    product = db.relationship('Products', backref='cart_items', lazy='joined')  


class Orders(db.Model):
    id = db.Column(db.Integer,primary_key=True)
    user_id = db.Column(db.Integer,db.ForeignKey('registration.id'),nullable=False)
    total = db.Column(db.Float,nullable=False)
    country	= db.Column(db.String, nullable=False)
    fname = db.Column(db.String, nullable=False)
    lname = db.Column(db.String, nullable=False)
    address	= db.Column(db.String, nullable=False)
    state = db.Column(db.String, nullable=False)
    zipcode	= db.Column(db.Integer, nullable=False)	
    email = db.Column(db.String, nullable=False)	
    phone_no = db.Column(db.String, nullable=False)	
    payment_method =  db.Column(db.String, nullable=False)	
    order_status = db.Column(db.String,nullable=False,default='Pending')	
    order_date = db.Column(db.String, nullable=False)	

    user =db.relationship('Registration',backref='orders')
    order_items =db.relationship('OrderItems',backref='order', cascade="all, delete-orphan")

class OrderItems(db.Model) :
    __tablename__ = 'orderitems'
    id = db.Column(db.Integer,primary_key=True)
    order_id = db.Column(db.Integer,db.ForeignKey('orders.id'),nullable=False)
    product_id = db.Column(db.Integer,db.ForeignKey('products.id'),nullable=False)
    quantity = db.Column(db.Integer,nullable=False,default=1)
    total_price = db.Column(DECIMAL(10, 2), nullable=False)

    product =db.relationship('Products')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method=='POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        con_password = request.form['con_password']

        if not name or not email or not password or not con_password:
            flash('Fill All the Fields','danger')
            return redirect('/register')

        if len(password) != 8 :
            flash('Password must be at least 8 characters long', 'danger')
            return redirect('/register')

        if password != con_password:
            flash('Password do not match','danger')
            return redirect('/register')

        existing_user = Registration.query.filter_by(email=email).first()

        if existing_user:
            flash('Email already registerd','warning')
            return redirect('/register')

        hashed_password = generate_password_hash(password)
            
        user = Registration(name=name,email=email,password=hashed_password)
        db.session.add(user)
        db.session.commit()
        flash('registered Successfully','success')
        return redirect('/login')
        
    return render_template('registration.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method=='POST':
        email = request.form['email'].strip().lower()
        password = request.form['password']

        user = Registration.query.filter_by(email=email).first()

        if not user:
            flash('No account found with that email','danger')
            return redirect('/login')
        if not check_password_hash(user.password,password):
            flash('Incorrect Password','danger')
            return redirect('/login')
        
        session['user'] = user.id
        flash('logged in successfully','success')
        return redirect('/')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    if 'user' in session:
        session.pop('user')
        flash('You have been logged out', 'info')
        return redirect('/login')

@app.route('/')
def home():
    products= Products.query.filter_by().all()[0:3]
    return render_template('index.html',products=products)

@app.route('/shop')
def shop():
    products= Products.query.filter_by().all()
    return render_template('shop.html',products=products)

@app.route('/service')
def service():
    products= Products.query.filter_by().all()[0:3]
    return render_template('services.html',products=products)

@app.route('/explore')
def explore():
    return render_template('explore.html')


@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/contact',methods=['GET','POST'])
def contact():
    if request.method=='POST':
        fname = request.form['fname']
        lname = request.form['lname']
        email = request.form['email']
        message = request.form['message']
        entry = Contacts(first_name=fname,last_name=lname,email=email,message=message)
        db.session.add(entry)
        db.session.commit()
    return render_template('contact.html')

@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    if 'user' not in session:
        flash('Login required','warning')
        return redirect('/login')
    
    user_id = session['user'] 

    product = Products.query.get_or_404(product_id)

    existing_item = Cart.query.filter_by(user_id=user_id,product_id=product.id).first()

    if existing_item:
        existing_item.quantity +=1
        existing_item.total = existing_item.quantity * product.price
    else:
        cart_item = Cart(user_id=user_id,product_id=product.id,quantity=1,total=product.price)    
        db.session.add(cart_item)

    db.session.commit()
    flash('item added to cart successfully','success')
    
    return redirect('/cart')

@app.route('/cart')
def view_cart():
    if 'user' not in session:
        flash('Login required','warning')
        return redirect('/login')
    
    user_id=session['user']

    cart_items = Cart.query.filter_by(user_id=user_id).all()
    subtotal = sum(item.total for item in cart_items)

    return render_template('cart.html',cart_items=cart_items,subtotal=subtotal)

@app.route('/update/<int:id>',methods=['POST'])
def update(id):
    if 'user' not in session:
            flash('login required','warning')
            return redirect('/login')

    quantity =int( request.form['quantity'])

    cart_item = Cart.query.get_or_404(id)

    cart_item.quantity = quantity
    cart_item.total = quantity*cart_item.product.price

    db.session.commit()
    return redirect('/cart')

@app.route('/delete/<int:id>')
def delete(id):
    if 'user' not in session:
        flash('login required','warning')
        render_template('/login')

    cart_item = Cart.query.filter_by(id=id).first()
    db.session.delete(cart_item)
    db.session.commit()
    return redirect('/cart')

@app.route('/checkout',methods=['GET','POST'])
def checkout():
    if not 'user' in session:
        flash('Login required','danger')
        return redirect('/login')

    user_id = session['user'] 

    cart_items = Cart.query.filter_by(user_id=user_id).all()

    if request.method == 'POST':
        country = request.form['country']
        fname = request.form['fname']
        lname = request.form['lname']
        address = request.form['address']
        state = request.form['state']
        zipcode = request.form['zipcode']
        email = request.form['email']
        phone_no = request.form['phoneno']
        payment_method = request.form.get('payment_method')
        order_date = datetime.now()
      
        total = sum(item.quantity*item.product.price for item in cart_items)

        order = Orders(user_id=user_id,country=country,fname=fname,lname=lname,address=address,state=state,zipcode=zipcode,email=email,
                   phone_no=phone_no,payment_method=payment_method,total=total,order_date=order_date)
    
        db.session.add(order)
        db.session.commit()
    
        for item in cart_items:
          product = Products.query.get(item.product_id)
          item_total = product.price * item.quantity

          order_item = OrderItems(
          order_id=order.id,
          product_id=product.id,
          quantity=item.quantity,
          total_price=item_total
          )
          db.session.add(order_item)

        db.session.commit()
        return redirect('/thankyou')
  
    # Cart.query.filter_by(user_id=user_id).delete()
    subtotal = sum(item.total for item in cart_items)
    
    return render_template('checkout.html',cart_items=cart_items,subtotal=subtotal)

@app.route('/orders')
def orders():
    if not 'user' in session:
        flash('Login required','danger')
        return redirect('/login')
    user_id = session['user'] 

    orders = Orders.query.filter_by(user_id=user_id).all()
    return render_template('orders.html',orders=orders)

@app.route('/thankyou')
def thankyou():
    return render_template('thankyou.html')

@app.route('/admin_login', methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username=='admin' and password=='admin@123':
            session['user']= username
            return redirect('/dashboard')
        else:
            flash('invalid username or password','danger')
    
    return render_template('admin_login.html')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    return render_template('dashboard.html')

@app.route('/dashboard/users')
def dashboard_users():
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    users = Registration.query.all()
    return render_template('user-list.html',users=users)

@app.route('/users/edit/<int:id>', methods=['GET','POST'])
def u_edit(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']

        user = Registration.query.filter_by(id=id).first()
   
        user.name = name
        user.email = email
        user.password = password

        db.session.commit()
        return redirect('/dashboard/users')
    
    user = Registration.query.filter_by(id=id).first()
    return render_template('user_edit.html',user=user)

@app.route('/users/delete/<int:id>')
def u_del(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    user = Registration.query.filter_by(id=id).first()
    db.session.delete(user)
    db.session.commit()
    return redirect('/dashboard/users')


@app.route('/dashboard/products')
def dashboard_products():
    if 'user' not in session and session['user'] != 'admin':
        return redirect('/admin_login')
    products = Products.query.all()
    return render_template('product-list.html',products=products)

@app.route('/products/edit/<int:id>', methods=['GET','POST'])
def p_edit(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    if request.method == 'POST':
        title = request.form['title']
        price = request.form['price']
        img = request.form['img']
        product = Products.query.filter_by(id=id).first()

        if id==0:
            product = Products(title=title,price=price,img=img)
            db.session.add(product)
        else:
            product.title = title
            product.price = price
            product.img = img

        db.session.commit()

        return redirect('/dashboard/products')
    
    product = Products.query.filter_by(id=id).first()
    return render_template('product_edit.html',product=product)

@app.route('/products/delete/<int:id>')
def p_del(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')

    product = Products.query.filter_by(id=id).first()
    db.session.delete(product)
    db.session.commit()
    return redirect('/dashboard/products')


@app.route('/dashboard/cart')
def dashboard_cart():
    if 'user'not in session and session['user'] != 'admin':
        return redirect('/admin_login')
    cart_items = Cart.query.all()
    return render_template('cart-list.html',cart_items=cart_items)

@app.route('/cart/delete/<int:id>')
def c_del(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    cart_item = Cart.query.filter_by(id=id).first()
    db.session.delete(cart_item)
    db.session.commit()
    return redirect('/dashboard/cart')

@app.route('/dashboard/orders')
def dashboard_orders():
    if 'user' not in session and session['user'] != 'admin':
        return redirect('/admin_login')
    orders = Orders.query.all()
    return render_template('order_list.html',orders=orders)


@app.route('/orders/edit/<int:id>', methods=['GET','POST'])
def o_edit(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')

    if request.method == 'POST':
        status = request.form['status']
       
        order = Orders.query.filter_by(id=id).first()

        order.order_status = status
           
        db.session.commit()

        return redirect('/dashboard/orders')
    
    order = Orders.query.filter_by(id=id).first()
    return render_template('order_edit.html',order=order)

@app.route('/orders/delete/<int:id>')
def o_del(id):
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    order = Orders.query.filter_by(id=id).first()
    db.session.delete(order)
    db.session.commit()
    return redirect('/dashboard/orders')

@app.route('/dashboard/contacts')
def contacts():
    if 'user' not  in session and session['user'] != 'admin':
        return redirect('/admin_login')
    
    contactss = Contacts.query.all()

    return render_template('contact_list.html',contactss=contactss)

@app.route('/ad_logout')
def ad_logout():
    if 'user' in session:
        session.pop('user')
        flash('You have been logged out', 'info')
        return redirect('/admin_login')


if __name__=='__main__':
    app.run(debug=True)

#API For Cart

# @app.route('/api/cart/<int:user_id>',methods=['GET'])
# def cart(user_id):
#     # data = request.get_json()
#     cart_items = Cart.query.filter_by(user_id=user_id).all()
#     return jsonify([{'cart_id':item.id, 'user_id' : item.user_id, 'product_id' : item.product_id, 'quantity' : item.quantity, 'total' : item.total}for item in cart_items])


if __name__=='__main__':
    app.run(debug=True)
    

