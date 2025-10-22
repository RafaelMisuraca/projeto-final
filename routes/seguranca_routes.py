import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/../'))

from models.models import db, Usuario
from flask import Blueprint, app, jsonify, request
from flask_jwt_extended import jwt_required
from werkzeug.security import check_password_hash
from flask_jwt_extended import create_access_token, get_jwt_identity

seguranca_bp = Blueprint('seguranca_bp', __name__)

# Route de alertas
@seguranca_bp.route("/api/seguranca/alertas", methods=["GET"])
@jwt_required()
def get_alertas():
    alertas = [
        {"id": 1, "tipo": "sensor", "mensagem": "Movimento detectado", "hora": "10:30"},
        {"id": 2, "tipo": "camera", "mensagem": "Atividade suspeita", "hora": "11:00"},
    ]
    return jsonify({"alertas_ativos": len(alertas), "dados": alertas})


