from flask import render_template, redirect, url_for, flash
from sitepessoal import app, database, limiter
from sitepessoal.forms import FormPedido
from sitepessoal.models import Pedido


@app.route('/', methods=['GET', 'POST'])
@limiter.limit("3 per minute; 10 per hour", methods=["POST"])
def home():
    form = FormPedido()

    if form.validate_on_submit():
        pedido = Pedido(nome=form.nome.data.strip(), telefone=form.telefone.data.strip(), email=form.email.data.strip(), demanda=form.demanda.data.strip())

        database.session.add(pedido)
        database.session.commit()

        flash('Solicitação enviada com sucesso!', 'success')
        return redirect(url_for('home', _anchor='contato'))

    return render_template('home.html', form=form)

# Página de erro 429
@app.errorhandler(429)
def erro_429(error):
    return render_template('429.html'), 429

@app.route('/privacidade')
def privacidade():
    return render_template('privacidade.html')

@app.route('/robots.txt')
def robots():
    return app.send_static_file('robots.txt')


@app.route('/sitemap.xml')
def sitemap():
    return app.send_static_file('sitemap.xml')