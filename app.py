from flask import Flask, redirect, url_for
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from models.models import db
from routes.recurso_routes import recursos_bp
from routes.seguranca_routes import seguranca_bp
from routes.usuario_routes import usuario_db
from routes.auth_routes import auth_bp
from routes.dashboard import dashboard_bp
import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))

app = Flask(__name__)

app.config['SECRET_KEY'] = 'wayne_industries_secret_key'
app.config['JWT_SECRET_KEY'] = 'uma_chave_secreta_super_segura'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///wayne_industries.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
jwt = JWTManager(app)
CORS(app)

app.register_blueprint(auth_bp)
app.register_blueprint(usuario_db)
app.register_blueprint(recursos_bp)
app.register_blueprint(seguranca_bp)
app.register_blueprint(dashboard_bp)

@app.route("/")
def index():
    return redirect(url_for('usuario_db.login_page'))

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
