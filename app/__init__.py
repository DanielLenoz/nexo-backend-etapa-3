import os
from flask import Flask, send_from_directory
from dotenv import load_dotenv
from app.extensions import init_cors


def create_app():
    load_dotenv()

    app = Flask(__name__)

    init_cors(app)

    from app.routes.auth import bp as auth_bp

    app.register_blueprint(auth_bp, url_prefix="/")

    from app.routes.users import bp as users_bp

    app.register_blueprint(users_bp, url_prefix="/")

    from app.routes.friends import bp as friends_bp

    app.register_blueprint(friends_bp, url_prefix="/")

    from app.routes.posts import bp as posts_bp

    app.register_blueprint(posts_bp, url_prefix="/")

    from app.routes.interactions import bp as interactions_bp

    app.register_blueprint(interactions_bp, url_prefix="/")

    @app.route("/uploads/<path:filename>")
    def serve_upload(filename):
        return send_from_directory(
            os.path.join(os.path.dirname(__file__), "../uploads"), filename
        )

    # @app.route("/uploads/<path:filename>")
    # def serve_upload(filename):
    #     """Servir archivos estáticos subidos en desarrollo.

    #     En producción es mejor que el servidor web (nginx, etc.) sirva
    #     directamente la carpeta `uploads/`.
    #     """
    #     upload_dir = os.path.abspath(
    #         os.path.join(os.path.dirname(__file__), "..", "uploads")
    #     )
    #     return send_from_directory(upload_dir, filename)

    return app
