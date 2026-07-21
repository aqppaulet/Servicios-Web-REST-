from pathlib import Path

from flask import Flask, jsonify

from .domain.exceptions import ConflictError, DomainValidationError, NotFoundError
from .infrastructure.database import db
from .presentation.controllers import caja_bp


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(
        __name__,
        instance_relative_config=True,
        instance_path=str(Path.cwd() / "instance"),
    )
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    app.config.from_mapping(
        SQLALCHEMY_DATABASE_URI=f"sqlite:///{Path(app.instance_path) / 'cierre_caja.db'}",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        JSON_SORT_KEYS=False,
    )
    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    app.register_blueprint(caja_bp)
    _register_error_handlers(app)

    with app.app_context():
        db.create_all()

    return app


def _register_error_handlers(app: Flask) -> None:
    @app.errorhandler(DomainValidationError)
    def handle_validation(error: DomainValidationError):
        return jsonify({"error": str(error)}), 400

    @app.errorhandler(NotFoundError)
    def handle_not_found(error: NotFoundError):
        return jsonify({"error": str(error)}), 404

    @app.errorhandler(ConflictError)
    def handle_conflict(error: ConflictError):
        return jsonify({"error": str(error)}), 409

    @app.errorhandler(404)
    def handle_route_not_found(_error):
        return jsonify({"error": "Ruta no encontrada"}), 404

    @app.errorhandler(405)
    def handle_method_not_allowed(_error):
        return jsonify({"error": "Método HTTP no permitido"}), 405
