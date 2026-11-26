from flask import Flask
import os
from config import Config
from .extensions import db, migrate, login_manager, socketio, csrf

def create_app(test_config=None):
    app = Flask(__name__)
    os.makedirs(app.instance_path, exist_ok=True)
    app.config.from_object(Config)
    if test_config: app.config.update(test_config)
    db.init_app(app); migrate.init_app(app, db); login_manager.init_app(app); socketio.init_app(app, cors_allowed_origins=[]); csrf.init_app(app)
    from .models import User
    @login_manager.user_loader
    def load_user(user_id): return db.session.get(User, int(user_id))
    from .routes import main, auth, api
    app.register_blueprint(main); app.register_blueprint(auth); app.register_blueprint(api, url_prefix='/api')
    from .chat import register_chat
    register_chat(socketio)
    @app.errorhandler(404)
    def not_found(_): return {'error': 'Not found'}, 404
    @app.errorhandler(500)
    def server_error(_): db.session.rollback(); return {'error': 'Something went wrong. Please try again.'}, 500
    return app
