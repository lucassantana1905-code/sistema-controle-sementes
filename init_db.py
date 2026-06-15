"""
Script de inicialização manual do banco de dados.

Como usar (opcional - o sistema já faz isso automaticamente ao iniciar):
    python init_db.py

Cria as tabelas do banco de dados e insere dados iniciais
(centros de armazenagem, usuários padrão e dados de exemplo).
"""

from app import create_app

app = create_app()

print()
print("=" * 50)
print("Banco de dados inicializado com sucesso!")
print()
print("Usuários de teste disponíveis:")
print("  Administrador -> admin@sementes.com / admin123")
print("  Operador      -> operador@sementes.com / operador123")
print("=" * 50)
print(">>> IMPORTANTE: troque essas senhas após o primeiro acesso! <<<")
