"""
Modelos do banco de dados (SQLAlchemy)
Sistema de Controle de Estoque de Sementes com Gestão de Pedidos
Cada classe representa uma tabela do banco, conforme o Diagrama ER do projeto.
"""

from datetime import datetime
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()


class Usuario(UserMixin, db.Model):
    """Usuários do sistema (Administrador ou Operador)."""
    __tablename__ = "usuario"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    senha_hash = db.Column(db.String(255), nullable=False)
    perfil = db.Column(db.String(20), nullable=False, default="operador")  # 'administrador' ou 'operador'
    ativo = db.Column(db.Boolean, default=True)

    def set_senha(self, senha):
        self.senha_hash = generate_password_hash(senha)

    def checar_senha(self, senha):
        return check_password_hash(self.senha_hash, senha)

    @property
    def is_admin(self):
        return self.perfil == "administrador"


class Centro(db.Model):
    """Centros de armazenagem (Goiás e Mato Grosso)."""
    __tablename__ = "centro"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(100), nullable=False)
    estado = db.Column(db.String(2), nullable=False)

    def __repr__(self):
        return f"{self.nome} ({self.estado})"


class Semente(db.Model):
    """Sementes cadastradas no sistema."""
    __tablename__ = "semente"

    id = db.Column(db.Integer, primary_key=True)
    cultura = db.Column(db.String(100), nullable=False)
    variedade = db.Column(db.String(100), nullable=False)
    lote = db.Column(db.String(50), nullable=False)
    validade = db.Column(db.Date, nullable=False)

    def __repr__(self):
        return f"{self.cultura} - {self.variedade} (Lote {self.lote})"


class Estoque(db.Model):
    """Quantidade de cada semente disponível em cada centro."""
    __tablename__ = "estoque"

    id = db.Column(db.Integer, primary_key=True)
    centro_id = db.Column(db.Integer, db.ForeignKey("centro.id"), nullable=False)
    semente_id = db.Column(db.Integer, db.ForeignKey("semente.id"), nullable=False)
    quantidade = db.Column(db.Float, nullable=False, default=0)
    data_atualizacao = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    centro = db.relationship("Centro", backref="estoques")
    semente = db.relationship("Semente", backref="estoques")

    __table_args__ = (db.UniqueConstraint("centro_id", "semente_id", name="uq_centro_semente"),)


class Produtor(db.Model):
    """Produtores rurais atendidos pelo sistema."""
    __tablename__ = "produtor"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(150), nullable=False)
    municipio = db.Column(db.String(100))
    estado = db.Column(db.String(2))
    contato = db.Column(db.String(100))


class Pedido(db.Model):
    """Pedidos de sementes feitos por produtores."""
    __tablename__ = "pedido"

    id = db.Column(db.Integer, primary_key=True)
    produtor_id = db.Column(db.Integer, db.ForeignKey("produtor.id"), nullable=False)
    centro_id = db.Column(db.Integer, db.ForeignKey("centro.id"), nullable=False)
    semente_id = db.Column(db.Integer, db.ForeignKey("semente.id"), nullable=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuario.id"), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(20), nullable=False, default="Pendente")  # Pendente, Confirmado, Cancelado
    data_pedido = db.Column(db.DateTime, default=datetime.utcnow)

    produtor = db.relationship("Produtor", backref="pedidos")
    centro = db.relationship("Centro", backref="pedidos")
    semente = db.relationship("Semente", backref="pedidos")
    usuario = db.relationship("Usuario", backref="pedidos")


class Movimentacao(db.Model):
    """Histórico de entradas e saídas de estoque."""
    __tablename__ = "movimentacao"

    id = db.Column(db.Integer, primary_key=True)
    estoque_id = db.Column(db.Integer, db.ForeignKey("estoque.id"), nullable=False)
    tipo = db.Column(db.String(10), nullable=False)  # 'entrada' ou 'saida'
    quantidade = db.Column(db.Float, nullable=False)
    data = db.Column(db.DateTime, default=datetime.utcnow)
    observacao = db.Column(db.String(255))

    estoque = db.relationship("Estoque", backref="movimentacoes")
