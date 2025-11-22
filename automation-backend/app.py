from flask import Flask, jsonify
from flask_cors import CORS
from config import FLASK_CONFIG
from routes.task_routes import task_bp
from routes.review_routes import review_bp
from routes.certificate_routes import certificate_bp


def create_app():
    """Create and configure Flask app."""
    app = Flask(__name__)
    
    # Enable CORS for Node.js backend
    CORS(app, origins=["http://localhost:3000", "http://localhost:4000"])
    
    # Configuration
    app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max
    
    # Register blueprints
    app.register_blueprint(task_bp)
    app.register_blueprint(review_bp)
    app.register_blueprint(certificate_bp)
    
    # Health check endpoint
    @app.route('/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'service': 'Intern Automation Backend'
        }), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'status': 'error',
            'message': 'Endpoint not found'
        }), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({
            'status': 'error',
            'message': 'Internal server error'
        }), 500
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(
        host=FLASK_CONFIG['HOST'],
        port=FLASK_CONFIG['PORT'],
        debug=FLASK_CONFIG['DEBUG']
    )
