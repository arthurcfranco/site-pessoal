from pathlib import Path
from getpass import getpass
from werkzeug.security import generate_password_hash

path = Path('.env')
if not path.exists():
    raise SystemExit('Arquivo .env ausente. Execute na raiz do projeto.')
usuario = input('Usuario do painel: ').strip()
senha = getpass('Senha (minimo 12 caracteres): ')
if not usuario or len(senha) < 12 or senha != getpass('Confirme a senha: '):
    raise SystemExit('Dados invalidos. Nenhuma alteracao realizada.')
if any(c in usuario for c in '\r\n\'"#\\'):
    raise SystemExit('Use um usuario simples, sem aspas ou caracteres especiais.')
linhas = [l for l in path.read_text(encoding='utf-8-sig').splitlines() if l.split('=',1)[0].strip() not in ('ADMIN_USUARIO','ADMIN_SENHA_HASH')]
linhas.extend([f"ADMIN_USUARIO='{usuario}'", f"ADMIN_SENHA_HASH='{generate_password_hash(senha)}'"])
path.write_text('\n'.join(linhas)+'\n', encoding='utf-8')
print('Credenciais configuradas.')
