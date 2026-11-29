import os
import re
import time
from functools import wraps
from flask import render_template, request, redirect, url_for, session, abort, flash
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField
from wtforms.validators import DataRequired, Length
from werkzeug.security import check_password_hash
from sqlalchemy import or_
from sitepessoal import app, database, limiter
from sitepessoal.models import Pedido
from datetime import datetime, timezone, timedelta


class LoginForm(FlaskForm):
    usuario = StringField('Usuário', validators=[DataRequired(), Length(max=100)])
    senha = PasswordField('Senha', validators=[DataRequired(), Length(max=256)])


class AcaoForm(FlaskForm):
    pass


# Tabela separada: não altera a estrutura dos pedidos existentes.
class PedidoAtendido(database.Model):
    pedido_id = database.Column(database.Integer, database.ForeignKey('pedido.id'), primary_key=True)


@app.cli.command('preparar-admin')
def preparar_admin():
    database.create_all()
    print('Banco preparado sem apagar pedidos existentes.')


def protegido(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        if not session.get('admin') or time.time() > session.get('admin_expira', 0):
            session.clear()
            return redirect(url_for('admin_login'))
        return func(*args, **kwargs)

    return wrapper


@app.after_request
def proteger_cache_admin(response):
    if request.path == '/admin' or request.path.startswith('/admin/'):
        response.headers['Cache-Control'] = 'no-store'
        response.headers['X-Frame-Options'] = 'DENY'
        response.headers['X-Content-Type-Options'] = 'nosniff'
    return response


@app.route('/admin/login', methods=['GET', 'POST'])
@limiter.limit("5 per minute", methods=["POST"])
def admin_login():
    form = LoginForm()
    if form.validate_on_submit():
        usuario = os.environ.get('ADMIN_USUARIO', '')
        senha_hash = os.environ.get('ADMIN_SENHA_HASH', '')
        if usuario and senha_hash and form.usuario.data == usuario and check_password_hash(senha_hash, form.senha.data):
            session.clear()
            session['admin'] = True
            session['admin_expira'] = time.time() + 3600
            return redirect(url_for('admin_painel'))
        flash('Usuário ou senha inválidos.')
    return render_template('admin_login.html', form=form)


@app.route('/admin')
@protegido
def admin_painel():
    busca = request.args.get('busca', '').strip()[:100]
    status = request.args.get('status', '')
    atendidos = {x.pedido_id for x in PedidoAtendido.query.all()}
    total = Pedido.query.count()
    quantidade_atendidos = Pedido.query.filter(Pedido.id.in_(atendidos)).count()
    query = Pedido.query
    if busca:
        query = query.filter(
            or_(Pedido.nome.contains(busca, autoescape=True), Pedido.email.contains(busca, autoescape=True)))
    if status == 'atendido':
        query = query.filter(Pedido.id.in_(atendidos))
    elif status == 'pendente':
        query = query.filter(~Pedido.id.in_(atendidos))
    pagina = query.order_by(Pedido.id.desc()).paginate(page=request.args.get('pagina', 1, type=int), per_page=20,
                                                       error_out=False)
    links = {}
    retencao = {}
    agora = datetime.now(timezone.utc).replace(tzinfo=None)
    for pedido in pagina.items:
        numero = re.sub(r'\D', '', pedido.telefone)
        if len(numero) in (10, 11):
            numero = '55' + numero
        if 12 <= len(numero) <= 15:
            links[pedido.id] = 'https://wa.me/' + numero
        referencia = pedido.ultimo_contato or pedido.data_recebimento
        vencimento = referencia + timedelta(days=180)
        retencao[pedido.id] = (vencimento.date() - agora.date()).days
    return render_template('admin_painel.html', pagina=pagina, atendidos=atendidos, total=total,
                           quantidade_atendidos=quantidade_atendidos, busca=busca, status=status, links=links,
                           retencao=retencao, form=AcaoForm())


@app.post('/admin/pedido/<int:pedido_id>/status')
@protegido
def admin_status(pedido_id):
    if not AcaoForm().validate_on_submit():
        abort(400)
    database.get_or_404(Pedido, pedido_id)
    registro = database.session.get(PedidoAtendido, pedido_id)
    if registro:
        database.session.delete(registro)
    else:
        database.session.add(PedidoAtendido(pedido_id=pedido_id))
    database.session.commit()
    return redirect(url_for('admin_painel'))


@app.post('/admin/sair')
@protegido
def admin_sair():
    if not AcaoForm().validate_on_submit():
        abort(400)
    session.clear()
    return redirect(url_for('admin_login'))


# Excluir solicitação
@app.post('/admin/pedido/<int:pedido_id>/excluir')
@protegido
def admin_excluir(pedido_id):
    if not AcaoForm().validate_on_submit():
        abort(400)

    pedido = database.get_or_404(Pedido, pedido_id)
    registro = database.session.get(PedidoAtendido, pedido_id)

    if registro:
        database.session.delete(registro)
        database.session.flush()

    database.session.delete(pedido)
    database.session.commit()

    flash('Solicitação excluída com sucesso!')
    return redirect(url_for('admin_painel'))


# Confirmar exclusão
@app.route('/admin/pedido/<int:pedido_id>/confirmar-exclusao')
@protegido
def admin_confirmar_exclusao(pedido_id):
    pedido = database.get_or_404(Pedido, pedido_id)
    return render_template('admin_excluir.html', pedido=pedido, form=AcaoForm())

# Registrar último contato
@app.post('/admin/pedido/<int:pedido_id>/contato')
@protegido
def admin_contato(pedido_id):
    if not AcaoForm().validate_on_submit():
        abort(400)

    pedido = database.get_or_404(Pedido, pedido_id)
    pedido.ultimo_contato = datetime.now(timezone.utc).replace(tzinfo=None)
    database.session.commit()

    flash('Contato registrado com sucesso!')
    return redirect(url_for('admin_painel'))


# Alterar situação da contratação
@app.post('/admin/pedido/<int:pedido_id>/contratado')
@protegido
def admin_contratado(pedido_id):
    if not AcaoForm().validate_on_submit():
        abort(400)

    pedido = database.get_or_404(Pedido, pedido_id)
    pedido.contratado = not pedido.contratado
    database.session.commit()

    flash('Situação da contratação atualizada!')
    return redirect(url_for('admin_painel'))
