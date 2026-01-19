from app import app
from models import db, User, Product, Order
from datetime import datetime

def seed_database():
    with app.app_context():
        # Drop all tables and recreate them
        db.drop_all()
        db.create_all()

        # Create user 'ram'
        ram = User(username='ram')
        ram.set_password('password123')
        db.session.add(ram)
        db.session.commit()

        # Create products
        product1 = Product(name='Laptop Pro', price=1200.00, description='A high-performance laptop for professionals.', image_url='https://placehold.co/600x400/581B98/FFFFFF/png?text=Laptop+Pro')
        product2 = Product(name='Smartphone X', price=800.00, description='The latest smartphone with amazing features.', image_url='https://placehold.co/600x400/9C1DE7/FFFFFF/png?text=Smartphone+X')
        product3 = Product(name='Tablet Lite', price=450.00, description='A lightweight tablet for media consumption.', image_url='https://placehold.co/600x400/581B98/FFFFFF/png?text=Tablet+Lite')
        product4 = Product(name='Wireless Headphones', price=150.00, description='Noise-cancelling headphones with great sound.', image_url='https://placehold.co/600x400/9C1DE7/FFFFFF/png?text=Headphones')

        db.session.add_all([product1, product2, product3, product4])
        db.session.commit()

        # Create orders for 'ram'
        order1 = Order(user_id=ram.id, product_id=product1.id, order_date=datetime(2023, 1, 15), status='Shipped')
        order2 = Order(user_id=ram.id, product_id=product2.id, order_date=datetime(2023, 1, 20), status='Delivered')
        order3 = Order(user_id=ram.id, product_id=product3.id, order_date=datetime.now(), status='Pending')

        db.session.add_all([order1, order2, order3])
        db.session.commit()

        print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
