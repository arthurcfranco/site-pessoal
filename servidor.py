import socket
from waitress import serve
from sitepessoal import app

proxy_ip = socket.gethostbyname('coolify-proxy')

serve(
    app,
    host='0.0.0.0',
    port=8000,
    trusted_proxy=proxy_ip,
    trusted_proxy_count=1,
    trusted_proxy_headers={
        'x-forwarded-for',
        'x-forwarded-proto'
    },
    clear_untrusted_proxy_headers=True,
    ident=''
)