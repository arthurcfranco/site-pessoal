const aviso = document.getElementById('aviso-cookies');
const aceitar = document.getElementById('aceitar-cookies');
const recusar = document.getElementById('recusar-cookies');
const configurar = document.getElementById('configurar-cookies');

const idAnalytics = 'G-2QB7RMN1M5';

function carregarAnalytics() {
    window['ga-disable-' + idAnalytics] = false;

    if (document.getElementById('google-analytics')) {
        return;
    }

    window.dataLayer = window.dataLayer || [];

    window.gtag = function () {
        window.dataLayer.push(arguments);
    };

    gtag('js', new Date());

    gtag('config', idAnalytics, {
        allow_google_signals: false,
        allow_ad_personalization_signals: false
    });

    const script = document.createElement('script');
    script.id = 'google-analytics';
    script.async = true;
    script.src = 'https://www.googletagmanager.com/gtag/js?id=' + idAnalytics;

    document.head.appendChild(script);
}

function removerCookiesAnalytics() {
    window['ga-disable-' + idAnalytics] = true;

    document.cookie.split(';').forEach(cookie => {
        const nome = cookie.split('=')[0].trim();

        if (nome === '_ga' || nome.startsWith('_ga_')) {
            document.cookie = nome + '=; Max-Age=0; path=/';
            document.cookie = nome + '=; Max-Age=0; path=/; domain=' + location.hostname;
            document.cookie = nome + '=; Max-Age=0; path=/; domain=arthurcfranco.com.br';
        }
    });
}

const preferencia = localStorage.getItem('consentimento-analytics');

if (preferencia === 'aceito') {
    carregarAnalytics();
} else if (preferencia !== 'recusado') {
    aviso.hidden = false;
}

aceitar.addEventListener('click', () => {
    localStorage.setItem('consentimento-analytics', 'aceito');
    aviso.hidden = true;
    carregarAnalytics();
});

recusar.addEventListener('click', () => {
    localStorage.setItem('consentimento-analytics', 'recusado');
    removerCookiesAnalytics();
    aviso.hidden = true;
    location.reload();
});

configurar.addEventListener('click', () => {
    aviso.hidden = false;
});