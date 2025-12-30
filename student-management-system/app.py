from flask import Flask
from backend.routes import bp
from backend.scheduler import start_scheduler, stop_scheduler
from backend import models
import os
import atexit

app = Flask(__name__)
app.secret_key = 'your-secret-key-change-this-in-production'  # Change in production!

# Configure session
app.config['SESSION_TYPE'] = 'filesystem'
app.config['PERMANENT_SESSION_LIFETIME'] = 3600  # 1 hour

# Register blueprint
app.register_blueprint(bp)

# Context processor to make school settings available in all templates
@app.context_processor
def inject_school_settings():
    school_settings = models.get_school_settings()
    return {
        'global_school_name': school_settings['school_name'] if school_settings else 'The NorthStar Academy',
        'global_school_logo': school_settings['school_logo'] if school_settings else None
    }

# Start scheduler for automatic tasks
scheduler = start_scheduler()

# Stop scheduler on application shutdown
atexit.register(lambda: stop_scheduler(scheduler))

if __name__ == '__main__':
    # Initialize database if it doesn't exist
    db_path = os.path.join(os.path.dirname(__file__), 'database', 'school.db')
    if not os.path.exists(db_path):
        print("Database not found. Initializing...")
        from database.init_db import init_database, create_sample_data
        init_database()
        create_sample_data()
        print("Database initialized successfully!")
    
    print("\n" + "="*50)
    print("  The NorthStar Academy")
    print("="*50)
    print("\nServer starting...")
    print("Access the application at: http://localhost:5000")
    print("\nDefault Admin Credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\n⚠️  IMPORTANT: Change the default password after first login!")
    print("\n📅 Automatic Features:")
    print("  - Monthly fee challans will be auto-generated on 1st of each month")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
