from app import create_app
from app.models import db

# Create the app instance
app = create_app()

# Initialize the database
with app.app_context():
    db.create_all()  # This will create all tables based on the models

if __name__ == "__main__":
    # Run the app
    app.run(debug=True)
