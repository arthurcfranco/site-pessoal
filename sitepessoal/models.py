from sitepessoal import database
from datetime import datetime

class Pedido(database.Model):
    id = database.Column(database.Integer, primary_key=True)
    nome = database.Column(database.String(100), nullable=False)
    telefone = database.Column(database.String(20), nullable=False)
    email = database.Column(database.String(120), nullable=False)
    demanda = database.Column(database.Text, nullable=False)
