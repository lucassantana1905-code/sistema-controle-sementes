"""
Sistema de Controle de Estoque de Sementes com Gestão de Pedidos
Projeto Tecnológico - Análise e Desenvolvimento de Sistemas

Arquivo principal da aplicação Flask.
Aqui ficam as rotas (telas) do sistema.
"""

from datetime import datetime, date
from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import (
    LoginManager, login_user, logout_user, login_required, current_user
)

from config import Config
from models import db, Usuario, Centro, Semente, Estoque, Produtor, Pedido, Movimentacao
from seed import seed_data


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Cria as tabelas (se não existirem) e insere dados iniciais.
    # Isso garante que o sistema funcione mesmo em serviços de hospedagem
    # gratuitos que não executam scripts separados de inicialização.
    with app.app_context():
        seed_data()

    login_manager = LoginManager()
    login_manager.login_view = "login"
    login_manager.login_message = "Faça login para acessar o sistema."
    login_manager.init_app(app)

    @login_manager.user_loader
    def load_user(user_id):
        return db.session.get(Usuario, int(user_id))

    # ---------------------------------------------------------------------
    # Decorator simples para rotas exclusivas do Administrador
    # ---------------------------------------------------------------------
    from functools import wraps

    def admin_required(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated or not current_user.is_admin:
                flash("Acesso restrito ao Administrador.", "danger")
                return redirect(url_for("dashboard"))
            return f(*args, **kwargs)
        return decorated

    # ---------------------------------------------------------------------
    # UC01 - Login / Logout
    # ---------------------------------------------------------------------
    @app.route("/")
    def index():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return redirect(url_for("login"))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            senha = request.form.get("senha", "")

            usuario = Usuario.query.filter_by(email=email).first()

            if usuario and usuario.checar_senha(senha):
                if not usuario.ativo:
                    flash("Este usuário está inativo. Contate o administrador.", "warning")
                    return redirect(url_for("login"))
                login_user(usuario)
                flash(f"Bem-vindo(a), {usuario.nome}!", "success")
                return redirect(url_for("dashboard"))

            flash("E-mail ou senha inválidos.", "danger")

        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("Você saiu do sistema.", "info")
        return redirect(url_for("login"))

    # ---------------------------------------------------------------------
    # UC07 - Painel de Controle (Dashboard)
    # ---------------------------------------------------------------------
    @app.route("/dashboard")
    @login_required
    def dashboard():
        centros = Centro.query.all()

        resumo_estoque = []
        for centro in centros:
            total = sum(e.quantidade for e in centro.estoques)
            resumo_estoque.append({"centro": centro, "total": total})

        pedidos_recentes = (
            Pedido.query.order_by(Pedido.data_pedido.desc()).limit(5).all()
        )

        total_sementes = Semente.query.count()
        total_produtores = Produtor.query.count()
        pedidos_pendentes = Pedido.query.filter_by(status="Pendente").count()

        return render_template(
            "dashboard.html",
            resumo_estoque=resumo_estoque,
            pedidos_recentes=pedidos_recentes,
            total_sementes=total_sementes,
            total_produtores=total_produtores,
            pedidos_pendentes=pedidos_pendentes,
        )

    # ---------------------------------------------------------------------
    # UC02 - Gerenciar Sementes
    # ---------------------------------------------------------------------
    @app.route("/sementes")
    @login_required
    def listar_sementes():
        sementes = Semente.query.order_by(Semente.cultura, Semente.variedade).all()
        return render_template("sementes.html", sementes=sementes)

    @app.route("/sementes/novo", methods=["GET", "POST"])
    @login_required
    def nova_semente():
        if request.method == "POST":
            try:
                semente = Semente(
                    cultura=request.form["cultura"].strip(),
                    variedade=request.form["variedade"].strip(),
                    lote=request.form["lote"].strip(),
                    validade=datetime.strptime(request.form["validade"], "%Y-%m-%d").date(),
                )
                db.session.add(semente)
                db.session.commit()

                # Cria registro de estoque zerado para cada centro existente
                for centro in Centro.query.all():
                    db.session.add(Estoque(centro_id=centro.id, semente_id=semente.id, quantidade=0))
                db.session.commit()

                flash("Semente cadastrada com sucesso!", "success")
                return redirect(url_for("listar_sementes"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao cadastrar semente: {e}", "danger")

        return render_template("semente_form.html", semente=None)

    @app.route("/sementes/<int:semente_id>/editar", methods=["GET", "POST"])
    @login_required
    def editar_semente(semente_id):
        semente = Semente.query.get_or_404(semente_id)

        if request.method == "POST":
            try:
                semente.cultura = request.form["cultura"].strip()
                semente.variedade = request.form["variedade"].strip()
                semente.lote = request.form["lote"].strip()
                semente.validade = datetime.strptime(request.form["validade"], "%Y-%m-%d").date()
                db.session.commit()
                flash("Semente atualizada com sucesso!", "success")
                return redirect(url_for("listar_sementes"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao atualizar semente: {e}", "danger")

        return render_template("semente_form.html", semente=semente)

    @app.route("/sementes/<int:semente_id>/excluir", methods=["POST"])
    @login_required
    def excluir_semente(semente_id):
        semente = Semente.query.get_or_404(semente_id)
        try:
            Estoque.query.filter_by(semente_id=semente.id).delete()
            db.session.delete(semente)
            db.session.commit()
            flash("Semente excluída com sucesso!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Não foi possível excluir esta semente: {e}", "danger")
        return redirect(url_for("listar_sementes"))

    # ---------------------------------------------------------------------
    # UC03 - Controlar Estoque
    # ---------------------------------------------------------------------
    @app.route("/estoque")
    @login_required
    def listar_estoque():
        centro_id = request.args.get("centro_id", type=int)
        centros = Centro.query.all()

        query = Estoque.query
        if centro_id:
            query = query.filter_by(centro_id=centro_id)

        estoques = query.join(Semente).join(Centro).order_by(Centro.nome, Semente.cultura).all()

        return render_template(
            "estoque.html", estoques=estoques, centros=centros, centro_id=centro_id
        )

    @app.route("/estoque/movimentacao", methods=["GET", "POST"])
    @login_required
    def nova_movimentacao():
        centros = Centro.query.all()
        sementes = Semente.query.order_by(Semente.cultura).all()

        if request.method == "POST":
            try:
                centro_id = int(request.form["centro_id"])
                semente_id = int(request.form["semente_id"])
                tipo = request.form["tipo"]  # entrada ou saida
                quantidade = float(request.form["quantidade"])
                observacao = request.form.get("observacao", "").strip()

                if quantidade <= 0:
                    flash("A quantidade deve ser maior que zero.", "warning")
                    return redirect(url_for("nova_movimentacao"))

                estoque = Estoque.query.filter_by(
                    centro_id=centro_id, semente_id=semente_id
                ).first()

                if not estoque:
                    estoque = Estoque(centro_id=centro_id, semente_id=semente_id, quantidade=0)
                    db.session.add(estoque)
                    db.session.flush()

                if tipo == "entrada":
                    estoque.quantidade += quantidade
                elif tipo == "saida":
                    if quantidade > estoque.quantidade:
                        flash("Quantidade de saída maior que o estoque disponível.", "danger")
                        return redirect(url_for("nova_movimentacao"))
                    estoque.quantidade -= quantidade
                else:
                    flash("Tipo de movimentação inválido.", "danger")
                    return redirect(url_for("nova_movimentacao"))

                movimentacao = Movimentacao(
                    estoque_id=estoque.id,
                    tipo=tipo,
                    quantidade=quantidade,
                    observacao=observacao,
                )
                db.session.add(movimentacao)
                db.session.commit()

                flash("Movimentação registrada com sucesso!", "success")
                return redirect(url_for("listar_estoque"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao registrar movimentação: {e}", "danger")

        return render_template("movimentacao_form.html", centros=centros, sementes=sementes)

    # ---------------------------------------------------------------------
    # UC04 - Cadastrar Produtores
    # ---------------------------------------------------------------------
    @app.route("/produtores")
    @login_required
    def listar_produtores():
        produtores = Produtor.query.order_by(Produtor.nome).all()
        return render_template("produtores.html", produtores=produtores)

    @app.route("/produtores/novo", methods=["GET", "POST"])
    @login_required
    def novo_produtor():
        if request.method == "POST":
            try:
                produtor = Produtor(
                    nome=request.form["nome"].strip(),
                    municipio=request.form.get("municipio", "").strip(),
                    estado=request.form.get("estado", "").strip().upper(),
                    contato=request.form.get("contato", "").strip(),
                )
                db.session.add(produtor)
                db.session.commit()
                flash("Produtor cadastrado com sucesso!", "success")
                return redirect(url_for("listar_produtores"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao cadastrar produtor: {e}", "danger")

        return render_template("produtor_form.html", produtor=None)

    @app.route("/produtores/<int:produtor_id>/editar", methods=["GET", "POST"])
    @login_required
    def editar_produtor(produtor_id):
        produtor = Produtor.query.get_or_404(produtor_id)

        if request.method == "POST":
            try:
                produtor.nome = request.form["nome"].strip()
                produtor.municipio = request.form.get("municipio", "").strip()
                produtor.estado = request.form.get("estado", "").strip().upper()
                produtor.contato = request.form.get("contato", "").strip()
                db.session.commit()
                flash("Produtor atualizado com sucesso!", "success")
                return redirect(url_for("listar_produtores"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao atualizar produtor: {e}", "danger")

        return render_template("produtor_form.html", produtor=produtor)

    @app.route("/produtores/<int:produtor_id>/excluir", methods=["POST"])
    @login_required
    def excluir_produtor(produtor_id):
        produtor = Produtor.query.get_or_404(produtor_id)
        try:
            if produtor.pedidos:
                flash("Não é possível excluir: este produtor possui pedidos vinculados.", "warning")
            else:
                db.session.delete(produtor)
                db.session.commit()
                flash("Produtor excluído com sucesso!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao excluir produtor: {e}", "danger")
        return redirect(url_for("listar_produtores"))

    # ---------------------------------------------------------------------
    # UC05 - Gerenciar Pedidos
    # ---------------------------------------------------------------------
    @app.route("/pedidos")
    @login_required
    def listar_pedidos():
        status = request.args.get("status", "")
        query = Pedido.query
        if status:
            query = query.filter_by(status=status)
        pedidos = query.order_by(Pedido.data_pedido.desc()).all()
        return render_template("pedidos.html", pedidos=pedidos, status=status)

    @app.route("/pedidos/novo", methods=["GET", "POST"])
    @login_required
    def novo_pedido():
        produtores = Produtor.query.order_by(Produtor.nome).all()
        centros = Centro.query.all()
        sementes = Semente.query.order_by(Semente.cultura).all()

        if request.method == "POST":
            try:
                produtor_id = int(request.form["produtor_id"])
                centro_id = int(request.form["centro_id"])
                semente_id = int(request.form["semente_id"])
                quantidade = float(request.form["quantidade"])

                if quantidade <= 0:
                    flash("A quantidade deve ser maior que zero.", "warning")
                    return redirect(url_for("novo_pedido"))

                pedido = Pedido(
                    produtor_id=produtor_id,
                    centro_id=centro_id,
                    semente_id=semente_id,
                    usuario_id=current_user.id,
                    quantidade=quantidade,
                    status="Pendente",
                )
                db.session.add(pedido)
                db.session.commit()

                flash("Pedido criado com sucesso! Confirme-o para dar baixa no estoque.", "success")
                return redirect(url_for("listar_pedidos"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao criar pedido: {e}", "danger")

        return render_template(
            "pedido_form.html", produtores=produtores, centros=centros, sementes=sementes
        )

    @app.route("/pedidos/<int:pedido_id>/confirmar", methods=["POST"])
    @login_required
    def confirmar_pedido(pedido_id):
        pedido = Pedido.query.get_or_404(pedido_id)

        if pedido.status != "Pendente":
            flash("Este pedido já foi processado.", "warning")
            return redirect(url_for("listar_pedidos"))

        try:
            estoque = Estoque.query.filter_by(
                centro_id=pedido.centro_id, semente_id=pedido.semente_id
            ).first()

            if not estoque or estoque.quantidade < pedido.quantidade:
                flash("Estoque insuficiente no centro selecionado para confirmar o pedido.", "danger")
                return redirect(url_for("listar_pedidos"))

            estoque.quantidade -= pedido.quantidade

            movimentacao = Movimentacao(
                estoque_id=estoque.id,
                tipo="saida",
                quantidade=pedido.quantidade,
                observacao=f"Saída referente ao Pedido #{pedido.id} - {pedido.produtor.nome}",
            )
            db.session.add(movimentacao)

            pedido.status = "Confirmado"
            db.session.commit()

            flash(f"Pedido #{pedido.id} confirmado e estoque atualizado!", "success")
        except Exception as e:
            db.session.rollback()
            flash(f"Erro ao confirmar pedido: {e}", "danger")

        return redirect(url_for("listar_pedidos"))

    @app.route("/pedidos/<int:pedido_id>/cancelar", methods=["POST"])
    @login_required
    def cancelar_pedido(pedido_id):
        pedido = Pedido.query.get_or_404(pedido_id)

        if pedido.status != "Pendente":
            flash("Apenas pedidos pendentes podem ser cancelados.", "warning")
            return redirect(url_for("listar_pedidos"))

        pedido.status = "Cancelado"
        db.session.commit()
        flash(f"Pedido #{pedido.id} cancelado.", "info")
        return redirect(url_for("listar_pedidos"))

    # ---------------------------------------------------------------------
    # UC06 - Consultar Histórico
    # ---------------------------------------------------------------------
    @app.route("/historico")
    @login_required
    def historico():
        centro_id = request.args.get("centro_id", type=int)
        centros = Centro.query.all()

        query = (
            Movimentacao.query.join(Estoque)
            .order_by(Movimentacao.data.desc())
        )
        if centro_id:
            query = query.filter(Estoque.centro_id == centro_id)

        movimentacoes = query.limit(200).all()

        return render_template(
            "historico.html", movimentacoes=movimentacoes, centros=centros, centro_id=centro_id
        )

    # ---------------------------------------------------------------------
    # UC08 - Gerenciar Usuários (somente Administrador)
    # ---------------------------------------------------------------------
    @app.route("/usuarios")
    @login_required
    @admin_required
    def listar_usuarios():
        usuarios = Usuario.query.order_by(Usuario.nome).all()
        return render_template("usuarios.html", usuarios=usuarios)

    @app.route("/usuarios/novo", methods=["GET", "POST"])
    @login_required
    @admin_required
    def novo_usuario():
        if request.method == "POST":
            try:
                email = request.form["email"].strip().lower()
                if Usuario.query.filter_by(email=email).first():
                    flash("Já existe um usuário com este e-mail.", "warning")
                    return redirect(url_for("novo_usuario"))

                usuario = Usuario(
                    nome=request.form["nome"].strip(),
                    email=email,
                    perfil=request.form["perfil"],
                    ativo=True,
                )
                usuario.set_senha(request.form["senha"])
                db.session.add(usuario)
                db.session.commit()
                flash("Usuário cadastrado com sucesso!", "success")
                return redirect(url_for("listar_usuarios"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao cadastrar usuário: {e}", "danger")

        return render_template("usuario_form.html", usuario=None)

    @app.route("/usuarios/<int:usuario_id>/editar", methods=["GET", "POST"])
    @login_required
    @admin_required
    def editar_usuario(usuario_id):
        usuario = Usuario.query.get_or_404(usuario_id)

        if request.method == "POST":
            try:
                usuario.nome = request.form["nome"].strip()
                usuario.perfil = request.form["perfil"]
                nova_senha = request.form.get("senha", "").strip()
                if nova_senha:
                    usuario.set_senha(nova_senha)
                db.session.commit()
                flash("Usuário atualizado com sucesso!", "success")
                return redirect(url_for("listar_usuarios"))
            except Exception as e:
                db.session.rollback()
                flash(f"Erro ao atualizar usuário: {e}", "danger")

        return render_template("usuario_form.html", usuario=usuario)

    @app.route("/usuarios/<int:usuario_id>/alternar-status", methods=["POST"])
    @login_required
    @admin_required
    def alternar_status_usuario(usuario_id):
        usuario = Usuario.query.get_or_404(usuario_id)

        if usuario.id == current_user.id:
            flash("Você não pode inativar seu próprio usuário.", "warning")
            return redirect(url_for("listar_usuarios"))

        usuario.ativo = not usuario.ativo
        db.session.commit()
        estado = "ativado" if usuario.ativo else "inativado"
        flash(f"Usuário {usuario.nome} {estado} com sucesso!", "success")
        return redirect(url_for("listar_usuarios"))

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
