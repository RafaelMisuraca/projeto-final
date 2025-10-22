import sys
import os
sys.path.append(os.path.abspath(os.path.dirname(__file__) + '/../'))

from models.models import db, Usuario
from flask import Blueprint, request, jsonify, render_template
from werkzeug.security import check_password_hash, generate_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity

auth_bp = Blueprint('auth_bp', __name__) 

@auth_bp.route('/register', methods=['GET'])
def register_page():
    return render_template('register.html')


@auth_bp.route('/api/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not all(k in data for k in ['nome', 'senha', 'papel']):
        return jsonify({"status": "erro", "mensagem": "Dados incompletos"}), 400

    papeis_validos = ['administrador', 'usuario', 'operador']
    if data['papel'] not in papeis_validos:
        return jsonify({"status": "erro", "mensagem": f"Papel inválido. Use: {', '.join(papeis_validos)}"}), 400

    usuario_existente = Usuario.query.filter_by(nome=data['nome']).first()
    if usuario_existente:
        return jsonify({"status": "erro", "mensagem": "Usuário já existe"}), 409

    hashed_password = generate_password_hash(data['senha'], method='pbkdf2:sha256')
    novo_usuario = Usuario(
        nome=data['nome'],
        senha=hashed_password,
        papel=data['papel']
    )

    db.session.add(novo_usuario)
    db.session.commit()

    return jsonify({"status": "sucesso", "mensagem": "Usuário registrado com sucesso"}), 201

@auth_bp.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    
    # Validação de dados
    if not data or not all(k in data for k in ['nome', 'senha']):
        return jsonify({"status": "erro", "mensagem": "Nome e senha são obrigatórios"}), 400
    
    nome = data.get('nome')
    senha = data.get('senha')
    
    # Busca o usuário
    usuario = Usuario.query.filter_by(nome=nome).first()
    
    # Verifica credenciais
    if not usuario or not check_password_hash(usuario.senha, senha):
        return jsonify({"status": "erro", "mensagem": "Credenciais inválidas"}), 401

    token = create_access_token(identity=str(usuario.id))
    
    return jsonify({
        "status": "sucesso",
        "mensagem": f"Bem-vindo, {usuario.nome}!",
        "usuario": usuario.to_dict(),
        "token": token
    }), 200

@auth_bp.route('/criar_teste', methods=['GET'])
def criar_teste():
    usuario_existente = Usuario.query.filter_by(nome='teste').first()
    if usuario_existente:
        return "Usuário de teste já existe!", 200

    novo = Usuario(
        nome='teste',
        senha=generate_password_hash('123456', method='pbkdf2:sha256'),
        papel='administrador'
    )
    db.session.add(novo)
    db.session.commit()
    return "Usuário de teste criado com sucesso!", 201
