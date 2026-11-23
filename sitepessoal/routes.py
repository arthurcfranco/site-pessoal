from flask import render_template, redirect, url_for, flash, request
from sitepessoal import app, database
from sitepessoal.forms import FormPedido
from sitepessoal.models import Pedido

@app.route('/', methods=['GET', 'POST'])
def home ():
    form = FormPedido()

    if form.validate_on_submit():
        print("FORMULÁRIO VALIDOU")

        pedido = Pedido(
            nome=form.nome.data,
            telefone=form.telefone.data,
            email=form.email.data,
            demanda=form.demanda.data
        )

        database.session.add(pedido)
        database.session.commit()

    return render_template('home.html', form=form)
