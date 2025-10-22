import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/../'))

from models.models import db, Usuario, Recurso
from flask import Blueprint, jsonify, request, render_template
from flask_jwt_extended import get_jwt_identity, jwt_required

recursos_bp = Blueprint('recursos_bp', __name__)

# GET - renderizar a página HTML de recursos
@recursos_bp.route('/recursos', methods=['GET'])
def recursos_page():
    return render_template('recursos.html')

# GET - listar todos os recursos
@recursos_bp.route("/api/recursos", methods=["GET"])
@jwt_required()
def get_recursos_db():
    recursos_db = Recurso.query.all()
    return jsonify({
        "recursos_disponiveis": len(recursos_db), 
        "dados": [r.to_dict() for r in recursos_db]
    })
    
# GET - buscar recurso por ID
@recursos_bp.route("/api/recursos/<id>", methods=["GET"])
@jwt_required()
def get_recurso_por_id(id):
    recurso = Recurso.query.get(int(id))
    if recurso:
        return jsonify(recurso.to_dict())
    return jsonify({"status": "erro", "mensagem": "Recurso não encontrado"}), 404


# POST - adicionar novo recurso
@recursos_bp.route("/api/recursos", methods=["POST"])
@jwt_required()
def adicionar_recurso_db():
    usuario_token_id = get_jwt_identity()
    usuario_logado = Usuario.query.get(int(usuario_token_id))
    
    if not usuario_logado:
        return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

    if usuario_logado.papel != "administrador":
        return jsonify({"status": "erro", "mensagem": "Acesso negado. Apenas administradores podem adicionar recursos."}), 403

    dados = request.get_json()
    if not dados or not all(k in dados for k in ["nome", "tipo", "quantidade", "status"]):
        return jsonify({"status": "erro", "mensagem": "Dados incompletos"}), 400

    novo_recurso = Recurso(
        nome=dados["nome"],
        tipo=dados["tipo"],
        quantidade=dados["quantidade"],
        status=dados["status"]
    )

    db.session.add(novo_recurso)
    db.session.commit()

    return jsonify({
        "status": "sucesso", 
        "novo_recurso": novo_recurso.to_dict()
    }), 201

# PUT - atualizar recurso
@recursos_bp.route("/api/recursos/<id>", methods=["PUT"])
@jwt_required()
def atualizar_recurso_db(id):
    usuario_token_id = get_jwt_identity()
    usuario_logado = Usuario.query.get(int(usuario_token_id))
    
    if not usuario_logado:
        return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

    if usuario_logado.papel != "administrador":
        return jsonify({"status": "erro", "mensagem": "Acesso negado. Apenas administradores podem atualizar recursos."}), 403
    
    recursos_db = Recurso.query.get(int(id))
    if not recursos_db:
        return jsonify({"status": "erro", "mensagem": "Recurso não encontrado"}), 404   
    
    dados = request.get_json()
    if not dados:
        return jsonify({"status": "erro", "mensagem": "Dados incompletos"}), 400    

    # Atualiza os campos do recurso
    recursos_db.nome = dados.get("nome", recursos_db.nome)
    recursos_db.tipo = dados.get("tipo", recursos_db.tipo)
    recursos_db.quantidade = dados.get("quantidade", recursos_db.quantidade)
    recursos_db.status = dados.get("status", recursos_db.status)

    db.session.commit()

    return jsonify({
        "status": "sucesso", 
        "recurso_atualizado": recursos_db.to_dict()
    }), 200

# DELETE - remover recurso
@recursos_bp.route("/api/recursos/<id>", methods=["DELETE"])
@jwt_required()
def remover_recurso_db(id):
    usuario_token_id = get_jwt_identity()
    usuario_logado = Usuario.query.get(int(usuario_token_id))
    
    if not usuario_logado:
        return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

    if usuario_logado.papel != "administrador":
        return jsonify({"status": "erro", "mensagem": "Acesso negado. Apenas administradores podem remover recursos."}), 403

    recurso = Recurso.query.get(int(id))
    if not recurso:
        return jsonify({"status": "erro", "mensagem": "Recurso não encontrado"}), 404
    
    nome_recurso = recurso.nome
    db.session.delete(recurso)
    db.session.commit()
    
    return jsonify({
        "status": "sucesso",
        "mensagem": f"Recurso {nome_recurso} removido com sucesso"
    }), 200
