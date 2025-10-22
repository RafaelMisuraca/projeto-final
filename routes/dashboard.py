import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/../'))

from models.models import db, Usuario, Recurso
from flask import Blueprint, jsonify, render_template
from flask_jwt_extended import jwt_required

dashboard_bp = Blueprint('dashboard_bp', __name__)

@dashboard_bp.route('/dashboard', methods=['GET'])
def get_dashboard():
    # Apenas renderiza a página - a verificação de autenticação é feita pelo JavaScript
    return render_template('dashboard.html')

@dashboard_bp.route('/api/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard_data():
    total_users = Usuario.query.count()
    total_resources = Recurso.query.count()

    return jsonify({
        "total_users": total_users,
        "total_resources": total_resources
    })
