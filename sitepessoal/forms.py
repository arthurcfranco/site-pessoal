from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email, Length, Regexp

def remover_espacos(valor):
    return valor.strip() if isinstance(valor, str) else valor

class FormPedido(FlaskForm):
    nome = StringField('Nome', filters=[remover_espacos], validators=[DataRequired(message='Informe seu nome.'), Length(min=2, max=100, message='O nome deve ter entre 2 e 100 caracteres.')])
    telefone = StringField('Whatsapp', filters=[remover_espacos], validators=[DataRequired(message='Informe seu WhatsApp.'), Length(min=10, max=20, message='Informe seu WhatsApp com DDD.'), Regexp(r'^(?:\+55\s?)?\(?[1-9][0-9]\)?\s?[0-9]{4,5}-?[0-9]{4}$', message='Informe um telefone válido com DDD.')])
    email = StringField('E-mail', filters=[remover_espacos], validators=[DataRequired(message='Informe seu e-mail.'), Email(message='Informe um e-mail válido.'), Length(max=120, message='O e-mail deve ter até 120 caracteres.')])
    demanda = TextAreaField('Descreva o que você precisa', filters=[remover_espacos], validators=[DataRequired(message='Descreva o que você precisa.'), Length(min=10, max=3000, message='A descrição deve ter entre 10 e 3000 caracteres.')])
    botao_submit = SubmitField('Enviar Pedido')