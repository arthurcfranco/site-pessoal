from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Email

class FormPedido(FlaskForm):
    nome = StringField('Nome', validators=[DataRequired()])
    telefone = StringField('Whatsapp', validators=[DataRequired()])
    email = StringField('E-mail', validators=[DataRequired(), Email()])
    demanda = TextAreaField('Descreva o que você precisa', validators=[DataRequired()])
    botao_submit = SubmitField('Enviar Pedido')

