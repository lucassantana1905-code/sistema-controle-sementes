"""
Funções para criação das tabelas e inserção de dados iniciais
(centros de armazenagem, usuários padrão e dados de exemplo).

Usado tanto pelo init_db.py (execução manual/local) quanto
automaticamente pelo app.py ao iniciar o sistema (necessário para
o deploy em serviços como o Render, que não executam scripts
separados de inicialização no plano gratuito).

Esta função é segura para ser chamada várias vezes: ela só insere
dados se as tabelas estiverem vazias.
"""

from datetime import date
from models import db, Usuario, Centro, Semente, Estoque, Produtor


def seed_data():
    db.create_all()

    # --- Centros de armazenagem ---
    if Centro.query.count() == 0:
        centro_go = Centro(nome="Centro de Armazenagem - Goiás", estado="GO")
        centro_mt = Centro(nome="Centro de Armazenagem - Mato Grosso", estado="MT")
        db.session.add_all([centro_go, centro_mt])
        db.session.commit()

    # --- Usuários padrão ---
    if Usuario.query.count() == 0:
        admin = Usuario(
            nome="Administrador",
            email="admin@sementes.com",
            perfil="administrador",
            ativo=True,
        )
        admin.set_senha("admin123")
        db.session.add(admin)

        operador = Usuario(
            nome="Operador",
            email="operador@sementes.com",
            perfil="operador",
            ativo=True,
        )
        operador.set_senha("operador123")
        db.session.add(operador)
        db.session.commit()

    # --- Sementes de exemplo ---
    if Semente.query.count() == 0:
        sementes_exemplo = [
            Semente(cultura="Soja", variedade="BRS 1003 IPRO", lote="L001", validade=date(2027, 6, 30)),
            Semente(cultura="Soja", variedade="TMG 7062 IPRO", lote="L002", validade=date(2027, 8, 15)),
            Semente(cultura="Milho", variedade="DKB 390", lote="L003", validade=date(2027, 5, 20)),
            Semente(cultura="Algodão", variedade="FM 985 GLT", lote="L004", validade=date(2027, 9, 10)),
        ]
        db.session.add_all(sementes_exemplo)
        db.session.commit()

        centros = Centro.query.all()
        for semente in sementes_exemplo:
            for centro in centros:
                db.session.add(Estoque(centro_id=centro.id, semente_id=semente.id, quantidade=500))
        db.session.commit()

    # --- Produtores de exemplo ---
    if Produtor.query.count() == 0:
        produtores_exemplo = [
            Produtor(nome="João da Silva", municipio="Rio Verde", estado="GO", contato="(64) 99999-0001"),
            Produtor(nome="Maria Oliveira", municipio="Sorriso", estado="MT", contato="(66) 99999-0002"),
        ]
        db.session.add_all(produtores_exemplo)
        db.session.commit()
