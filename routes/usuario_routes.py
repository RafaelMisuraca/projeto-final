import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/../'))

from models.models import db, Usuario

from flask import Blueprint, app, jsonify, render_template, request
from models.models import db, Usuario
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token, get_jwt_identity, jwt_required

usuario_db = Blueprint('usuario_db', __name__)

# Metodo GET 
@usuario_db.route('/api/usuarios', methods=['GET'])
@jwt_required()
def get_usuarios():
    usuarios = Usuario.query.all()
    return jsonify([usuario.to_dict() for usuario in usuarios])

@usuario_db.route("/api/usuarios/<id>", methods=["GET"])
@jwt_required()
def get_usuario_por_id(id):
    usuario = Usuario.query.get(id)
    if usuario:
        return jsonify(usuario.to_dict())
    return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

# Metodo POST
@usuario_db.route('/api/usuarios', methods=['POST'])
@jwt_required()
def create_usuario():
    data = request.get_json()

    if not data or not all(k in data for k in ['nome', 'senha', 'papel']):
        return jsonify({"status": "erro", "mensagem": "Dados incompletos"}), 400
    
    papeis_validos = ['administrador', 'usuario', 'operador']
    if data['papel'] not in papeis_validos:
        return jsonify({"status": "erro", "mensagem": f"Papel inválido. Use: {', '.join(papeis_validos)}"}), 400
    
    usuario_existente = Usuario.query.filter_by(nome=data['nome']).first()
    if usuario_existente:
        return jsonify({"status": "erro", "mensagem": "Usuário já existe"}), 409
    
    novo_usuario = Usuario(
        nome=data['nome'],
        senha=generate_password_hash(data['senha'], method='pbkdf2:sha256'),
        papel=data['papel']
    )

    db.session.add(novo_usuario)
    db.session.commit()

    return jsonify({"status": "sucesso", "usuario": novo_usuario.to_dict()}), 201

# Metodo PUT
@usuario_db.route('/api/usuarios/<id>', methods=['PUT'])
@jwt_required()
def update_usuario(id):
    id = int(id)
    
    usuario_token_id = int(get_jwt_identity())
    usuario_logado = Usuario.query.get(usuario_token_id)
    
    if not usuario_logado:
        return jsonify({"status": "erro", "mensagem": "Usuário não autenticado"}), 401

    if usuario_logado.id != id and usuario_logado.papel != "administrador":
        return jsonify({"status": "erro", "mensagem": "Acesso negado. Você só pode atualizar seu próprio usuário ou deve ser um administrador."}), 403

    data = request.get_json()
    usuario = Usuario.query.get(id)
    if not usuario:
        return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

    usuario.nome = data.get('nome', usuario.nome)
    if 'senha' in data:
        usuario.senha = generate_password_hash(data['senha'], method='pbkdf2:sha256')

    if usuario_logado.papel == "administrador":
        usuario.papel = data.get('papel', usuario.papel)

    db.session.commit()
    return jsonify({"status": "sucesso", "usuario": usuario.to_dict()}), 200


@usuario_db.route('/api/usuarios/<id>/alterar_senha', methods=['PUT'])
@jwt_required()
def alterar_senha(id):
    data = request.get_json()
    
    usuario_token_id = int(get_jwt_identity())

    usuario = Usuario.query.get(id)
    if not usuario:
        return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

    usuario_logado = Usuario.query.get(usuario_token_id)
    
    if not usuario_logado:
        return jsonify({"status": "erro", "mensagem": "Usuário não autenticado"}), 401

    if usuario_logado.id != usuario.id and usuario_logado.papel != "administrador":
        return jsonify({"status": "erro", "mensagem": "Acesso negado. Você só pode alterar sua própria senha ou deve ser um administrador."}), 403
    
    nova_senha = data.get('senha')
    if not nova_senha:
        return jsonify({"status": "erro", "mensagem": "Senha não fornecida"}), 400

    usuario.senha = generate_password_hash(nova_senha, method='pbkdf2:sha256')

    db.session.commit()
    return jsonify({"status": "sucesso", "mensagem": "Senha alterada com sucesso"}), 200

# Método DELETE
@usuario_db.route("/api/usuarios/<id>", methods=["DELETE"])
@jwt_required()
def deletar_usuario(id):
    id = int(id)
    
    usuario_token_id = int(get_jwt_identity())
    usuario_logado = Usuario.query.get(usuario_token_id)
    
    if not usuario_logado:
        return jsonify({"status": "erro", "mensagem": "Usuário não autenticado"}), 401

    if usuario_logado.papel != "administrador":
        return jsonify({"status": "erro", "mensagem": "Acesso negado. Apenas administradores podem remover usuários."}), 403
    
    usuario = Usuario.query.get(id)
    if not usuario:
        return jsonify({"status": "erro", "mensagem": "Usuário não encontrado"}), 404

    db.session.delete(usuario)
    db.session.commit()

    return jsonify({"status": "sucesso", "mensagem": f"Usuário {usuario.nome} removido com sucesso"}), 200


@usuario_db.route('/login', methods=['GET'])
def login_page():
    return render_template('login.html')

@usuario_db.route('/usuarios', methods=['GET'])
def usuarios_page():
    return render_template('usuarios.html')
