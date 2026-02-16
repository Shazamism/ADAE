from flask import Flask
from flask_cors import CORS
from config import Config
from routes.api import api_bp
# from routes.auth import auth_bp # To be implemented later

def create_app():
    app = Flask(__name__, static_folder=Config.STATIC_FOLDER)
    app.config.from_object(Config)

    CORS(app)

    # Register Blueprints
    app.register_blueprint(api_bp, url_prefix='/api')
    # app.register_blueprint(auth_bp, url_prefix='/auth')

    @app.route('/')
    def index():
        return "ADAE Backend is running. Access API at /api", 200
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
