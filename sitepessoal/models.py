from sitepessoal import database
from datetime import datetime, timezone


class Pedido(database.Model):
    id = database.Column(database.Integer, primary_key=True)
    nome = database.Column(database.String(100), nullable=False)
    telefone = database.Column(database.String(20), nullable=False)
    email = database.Column(database.String(120), nullable=False)
    demanda = database.Column(database.Text, nullable=False)
    data_recebimento = database.Column(database.DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    ultimo_contato = database.Column(database.DateTime, nullable=True)
    contratado = database.Column(database.Boolean, default=False, nullable=False)