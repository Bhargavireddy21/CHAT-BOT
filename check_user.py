from app import app
from models import User

def check_user(username):
    with app.app_context():
        user = User.query.filter_by(username=username).first()
        if user:
            print(f"User '{username}' found in the database.")
        else:
            print(f"User '{username}' not found in the database.")

if __name__ == '__main__':
    check_user('baggu')
