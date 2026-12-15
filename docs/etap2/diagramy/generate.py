#!/usr/bin/env python3
"""Generuje diagramy C4 architektury Absolute Cinema.

Wymaga Graphviz (`dot`) w PATH. Uruchomienie:
    python3 docs/etap2/diagramy/generate.py
Wynik: src/*.dot, png/*.png (250 dpi), svg/*.svg
"""
import pathlib
import re
import subprocess

ROOT = pathlib.Path(__file__).resolve().parent

PER = '#08427B'   # osoba
SYS = '#1168BD'   # projektowany system
CON = '#438DD5'   # kontener
CMP = '#85BBF0'   # komponent
DB = '#2E6DA4'    # baza danych / broker
EXT = '#7A7A7A'   # system zewnętrzny
DARK = '#0b2a4a'  # tekst na jasnym tle

HEAD = '''digraph G {
graph [fontname="Liberation Sans", rankdir=TB, splines=true, nodesep=0.35, ranksep=0.55, pad=0.15, newrank=true, compound=true];
node [fontname="Liberation Sans", fontcolor="white", style="rounded,filled", shape=box, margin="0.12,0.06", color="#2b2b2b", penwidth=0.8];
edge [fontname="Liberation Sans", fontsize=13, color="#4a4a4a", fontcolor="#222222", arrowsize=0.8, penwidth=1.1];
'''


def label(name, kind, desc=''):
    d = f'<tr><td><font point-size="13">{desc}</font></td></tr>' if desc else ''
    return (f'<<table border="0" cellborder="0" cellspacing="1"><tr><td><font point-size="17"><b>{name}</b></font></td></tr>'
            f'<tr><td><font point-size="12">[{kind}]</font></td></tr>{d}</table>>')


def node(id, name, kind, desc, fill, fc='white', shape='box'):
    style = 'filled' if shape == 'cylinder' else 'rounded,filled'
    return f'{id} [label={label(name, kind, desc)}, fillcolor="{fill}", fontcolor="{fc}", shape={shape}, style="{style}"];\n'


def person(id, name, desc=''):
    return node(id, name, 'Osoba', desc, PER)


def comp(id, name, desc, kind='Komponent'):
    return node(id, name, kind, desc, CMP, fc=DARK)


def same_rank(*nodes, order=True):
    s = '{rank=same; ' + ''.join(nodes) + '}\n'
    ids = [n.split(' ', 1)[0] for n in nodes]
    if order and len(ids) > 1:
        s += ' -> '.join(ids) + ' [style=invis];\n'
    return s


def cluster(id, title, inner, color='#1168BD', style='dashed,rounded'):
    return (f'subgraph cluster_{id} {{ label=<<font point-size="15" color="{color}"><b>{title}</b></font>>; '
            f'style="{style}"; color="{color}"; penwidth=1.5; margin=14;\n{inner}}}\n')


def legend(items, note=''):
    rows = ''.join(f'<tr><td bgcolor="{c}" width="18" height="14"></td><td align="left"><font color="#222222" point-size="13">{t}</font></td></tr>'
                   for c, t in items)
    n = f'<tr><td colspan="2" align="left"><font color="#222222" point-size="12">{note}</font></td></tr>' if note else ''
    return (f'legend [shape=plaintext, style="", label=<<table border="0" cellspacing="3"><tr><td colspan="2" align="left">'
            f'<font color="#222222" point-size="13"><b>Legenda</b></font></td></tr>{rows}{n}</table>>];\n')


D = {}

# ---------------------------------------------------------------- C4 L1
d = HEAD + 'graph [nodesep=0.5, ranksep=0.8];\n'
d += same_rank(person('klient', 'Klient', 'kupuje bilety,<br/>zbiera punkty'),
               person('kontroler', 'Kontroler', 'skanuje<br/>bilety QR'),
               person('manager', 'Manager kina', 'seanse i cenniki<br/>swojego kina'),
               person('admin', 'Administrator', 'struktura sieci,<br/>pracownicy, nagrody'))
d += node('sys', 'Absolute Cinema', 'System', 'repertuar i sale (RS)<br/>sprzedaż i bilety (SB)<br/>program lojalnościowy (LO)', SYS)
d += same_rank(node('stripe', 'Stripe', 'System zewn.', 'płatności, zwroty', EXT),
               node('smtp', 'Serwer poczty', 'System zewn.', 'e-maile z biletami', EXT),
               node('tmdb', 'TMDB API', 'System zewn.', 'dane filmów', EXT))
d += '''klient -> sys [label=" zakup, zwrot,\\n konto"]; kontroler -> sys [label=" walidacja QR"];
manager -> sys [label=" repertuar,\\n raporty"]; admin -> sys [label=" kina, sale,\\n nagrody"];
sys -> stripe [label=" płatności,\\n zwroty, webhook", dir=both]; sys -> smtp [label=" bilety,\\n powiadomienia"]; sys -> tmdb [label=" import\\n filmów"];
}'''
D['c4_l1_kontekst'] = d

# ---------------------------------------------------------------- C4 L2
d = HEAD
d += same_rank(person('manager', 'Manager kina'), person('admin', 'Administrator'),
               person('klient', 'Klient', 'komputer / telefon'), person('kontroler', 'Kontroler', 'Zebra / telefon'))
inner = same_rank(node('panel', 'Panel webowy<br/>pracownika', 'React, SPA', 'repertuar, sale, nagrody', CON),
                  node('web', 'Aplikacja webowa<br/>klienta', 'React, SPA', 'zakup, bilety, konto', CON),
                  node('mob', 'Aplikacja mobilna<br/>kontrolera', 'React, PWA', 'skaner QR', CON))
inner += same_rank(node('rs', 'Serwis RS', 'Python / FastAPI', 'repertuar i sale', CON),
                   node('sb', 'Serwis SB', 'Python / FastAPI', 'sprzedaż i bilety', CON),
                   node('lo', 'Serwis LO', 'Python / FastAPI', 'lojalność', CON))
inner += same_rank(node('dbrs', 'Baza RS', 'PostgreSQL', '', DB, shape='cylinder'),
                   node('dbsb', 'Baza SB', 'PostgreSQL', '', DB, shape='cylinder'),
                   node('mq', 'Broker', 'RabbitMQ', 'zdarzenia', DB, shape='cylinder'),
                   node('dblo', 'Baza LO', 'PostgreSQL', '', DB, shape='cylinder'))
d += cluster('sys', 'Absolute Cinema [System]', inner)
d += same_rank(node('tmdb', 'TMDB API', 'System zewn.', '', EXT), node('stripe', 'Stripe', 'System zewn.', '', EXT),
               node('smtp', 'Serwer poczty', 'System zewn.', '', EXT),
               legend([(PER, 'Osoba'), (CON, 'Kontener aplikacyjny'), (DB, 'Baza danych / broker'), (EXT, 'System zewnętrzny')],
                      'Aplikacje → serwisy: REST/HTTPS przez ALB<br align="left"/>Serwisy ↔ broker: AMQP<br align="left"/>'))
d += 'dbrs -> tmdb [style=invis]; dbsb -> stripe [style=invis]; mq -> smtp [style=invis]; dblo -> legend [style=invis];\n'
d += '''manager -> panel; admin -> panel; klient -> web; kontroler -> mob;
panel -> rs [label=" zarządzanie"]; panel -> lo [label=" nagrody"];
web -> rs [label=" repertuar"]; web -> sb [label=" zakup, zwroty"]; web -> lo [label=" konto, kupony"];
mob -> sb [label=" walidacja QR"]; mob -> rs [label=" logowanie", style=dashed];
rs -> sb [label="plan sali", dir=back]; sb -> lo [label="kupon"];
rs -> dbrs; sb -> dbsb; lo -> dblo;
rs -> mq [label=" zdarzenia seansów"]; mq -> sb [label=" zdarzenia\\n seansów"];
sb -> mq [label=" zakupy,\\n zwroty"]; mq -> lo [label=" zakupy,\\n zwroty"];
lo -> mq [label=" usunięcie\\n konta", style=dashed, constraint=false];
sb -> stripe [label=" płatności", dir=both]; sb -> smtp [label=" e-maile"]; rs -> tmdb [label=" import filmów"];
}'''
D['c4_l2_kontenery'] = d

# ---------------------------------------------------------------- C4 L3: aplikacja webowa klienta
d = HEAD.replace('nodesep=0.35', 'nodesep=0.25')
d += person('klient', 'Klient', 'przeglądarka')
inner = comp('shell', 'Powłoka i routing', 'nawigacja, ochrona tras')
inner += same_rank(*[comp(i, n, ds, 'Moduł') for i, n, ds in [
    ('rep', 'Repertuar', 'seanse wg dni'), ('plan', 'Plan sali', 'wybór 1–10 miejsc'),
    ('zam', 'Zamówienie', 'blokada 10 min,<br/>bilety, kupon'), ('plat', 'Płatność', 'przekierowanie<br/>do Stripe'),
    ('bil', 'Bilety i zwroty', 'QR, zwrot'), ('konto', 'Konto i lojalność', 'punkty, nagrody,<br/>kupony')]])
inner += same_rank(comp('apirs', 'Klient API RS', ''), comp('apisb', 'Klient API SB', ''), comp('auth', 'Sesja', 'JWT'),
                   comp('apilo', 'Klient API LO', ''), comp('ui', 'Biblioteka UI', 'wspólne widoki'))
d += cluster('web', 'Aplikacja webowa klienta [Kontener: React + TypeScript]', inner)
d += same_rank(node('rs', 'Serwis RS', 'Kontener', '', CON), node('sb', 'Serwis SB', 'Kontener', '', CON),
               node('lo', 'Serwis LO', 'Kontener', '', CON), node('stripe', 'Stripe Checkout', 'System zewn.', '', EXT))
d += '''klient -> shell;
shell -> rep; shell -> plan; shell -> zam; shell -> plat; shell -> bil; shell -> konto;
rep -> apirs; plan -> apirs; plan -> apisb; zam -> apisb; plat -> apisb; bil -> apisb; konto -> apilo; konto -> auth;
apirs -> rs [label=" REST"]; apisb -> sb [label=" REST"]; apilo -> lo [label=" REST"];
plat -> stripe [label=" przekierowanie", style=dashed]; ui -> stripe [style=invis];
}'''
D['c4_l3_web_klienta'] = d


# ---------------------------------------------------------------- C4 L3: serwisy
def service(title, callers, api, modules, infra, externals, edges, db_name):
    d = HEAD.replace('nodesep=0.35', 'nodesep=0.22').replace('ranksep=0.55', 'ranksep=0.5')
    d += same_rank(*callers)
    inner = same_rank(*api)
    inner += same_rank(*modules)
    inner += same_rank(*infra)
    d += cluster('svc', title, inner)
    d += same_rank(*externals)
    d += edges + '}'
    return d


D['c4_l3_sb'] = service(
    'Serwis SB — Sprzedaż i bilety [Kontener: Python / FastAPI]',
    [node('web', 'Aplikacja webowa', 'Kontener', '', CON), node('mob', 'Aplikacja kontrolera', 'Kontener', '', CON)],
    [comp('cons', 'Konsument zdarzeń', 'seanse RS,<br/>usunięcie konta', 'Komponent: aio-pika'),
     comp('api', 'API REST', 'plan sali, zamówienia,<br/>bilety, zwroty, skany', 'Komponent: routery FastAPI'),
     comp('hook', 'Webhook Stripe', 'weryfikacja podpisu', 'Komponent: endpoint')],
    [comp('rez', 'Rezerwacje', 'replika seansu, blokady<br/>1–10 miejsc, wygaszanie'),
     comp('zwr', 'Zwroty', 'zwrot klienta,<br/>odwołanie seansu'),
     comp('zam', 'Zamówienia i wycena', 'cennik seansu,<br/>kupon, kwoty'),
     comp('bil', 'Bilety i kontrola', 'token QR, walidacja,<br/>rejestr Skan'),
     comp('plat', 'Płatności', 'sesje, idempotencja<br/>webhooka')],
    [comp('adrs', 'Klient RS', 'plan sali, cennik', 'Komponent: adapter REST'),
     comp('repo', 'Repozytoria', 'SQLAlchemy, transakcje', 'Komponent: infrastruktura'),
     comp('outbox', 'Publikator outbox', 'zdarzenia SB', 'Komponent: proces'),
     comp('adlo', 'Klient LO', 'kupony', 'Komponent: adapter REST'),
     comp('admail', 'Adapter SMTP', 'e-maile', 'Komponent: adapter'),
     comp('adstripe', 'Adapter Stripe', 'sesje, zwroty', 'Komponent: adapter')],
    [node('rs', 'Serwis RS', 'Kontener', '', CON), node('db', 'Baza SB', 'PostgreSQL', '', DB, shape='cylinder'),
     node('mq', 'Broker', 'RabbitMQ', '', DB, shape='cylinder'), node('lo', 'Serwis LO', 'Kontener', '', CON),
     node('smtp', 'Serwer poczty', 'System zewn.', '', EXT), node('stripe', 'Stripe', 'System zewn.', '', EXT)],
    '''web -> api [label=" REST"]; mob -> api [label=" REST"];
mq -> cons [label=" AMQP", constraint=false]; stripe -> hook [label=" webhook", constraint=false];
cons -> rez [label=" publikacja"]; cons -> zwr [label=" odwołanie"];
api -> rez; api -> zam; api -> bil; api -> zwr; hook -> plat;
plat -> bil [label=" wystaw bilety", constraint=false];
rez -> repo; rez -> adrs; zwr -> repo; zwr -> adstripe; zam -> repo; zam -> adlo; bil -> repo; bil -> admail; plat -> adstripe; plat -> repo;
repo -> db [label=" SQL"]; outbox -> db [label=" outbox", dir=back]; outbox -> mq [label=" AMQP"];
adrs -> rs [label=" REST"]; adlo -> lo [label=" REST"]; adstripe -> stripe [label=" HTTPS"]; admail -> smtp [label=" SMTP"];
''', 'Baza SB')

D['c4_l3_rs'] = service(
    'Serwis RS — Repertuar i sale [Kontener: Python / FastAPI]',
    [node('panel', 'Panel pracownika', 'Kontener', '', CON), node('web', 'Aplikacja webowa', 'Kontener', '', CON),
     node('mob', 'Aplikacja kontrolera', 'Kontener', '', CON)],
    [comp('api', 'API REST', 'repertuar, plan sali,<br/>zarządzanie, raporty', 'Komponent: routery FastAPI'),
     comp('auth', 'Uwierzytelnianie<br/>pracowników', 'JWT, role, kino', 'Komponent')],
    [comp('struct', 'Struktura sieci', 'kina, sale, miejsca,<br/>pracownicy'),
     comp('cen', 'Cenniki', 'rodzaj biletu,<br/>typ miejsca, 3D'),
     comp('har', 'Harmonogram seansów', 'kolizje, publikacja,<br/>odwołanie'),
     comp('film', 'Katalog filmów', 'import TMDB,<br/>dodanie ręczne'),
     comp('rap', 'Raporty', 'sprzedaż i obłożenie')],
    [comp('repo', 'Repozytoria', 'SQLAlchemy, transakcje', 'Komponent: infrastruktura'),
     comp('outbox', 'Publikator outbox', 'SeansOpublikowany,<br/>SeansOdwolany', 'Komponent: proces'),
     comp('cons', 'Konsument zdarzeń', 'anonimizacja<br/>(usunięcie konta)', 'Komponent: aio-pika'),
     comp('adtmdb', 'Adapter TMDB', 'wyszukiwanie filmów', 'Komponent: adapter')],
    [node('db', 'Baza RS', 'PostgreSQL', '', DB, shape='cylinder'), node('mq', 'Broker', 'RabbitMQ', '', DB, shape='cylinder'),
     node('tmdb', 'TMDB API', 'System zewn.', '', EXT), node('sb', 'Serwis SB', 'Kontener', '', CON)],
    '''panel -> api [label=" REST"]; web -> api [label=" REST"]; mob -> auth [label=" logowanie"];
sb -> api [label=" plan sali [REST]", constraint=false]; rap -> sb [label=" agregaty sprzedaży", style=dashed];
api -> auth [constraint=false]; api -> struct; api -> cen; api -> har; api -> film; api -> rap;
struct -> repo; cen -> repo; har -> repo; film -> repo; film -> adtmdb;
cons -> repo [constraint=false]; mq -> cons [label=" AMQP", constraint=false];
repo -> db [label=" SQL"]; outbox -> db [label=" outbox", dir=back]; outbox -> mq [label=" AMQP"];
adtmdb -> tmdb [label=" HTTPS"];
''', 'Baza RS')

D['c4_l3_lo'] = service(
    'Serwis LO — Program lojalnościowy [Kontener: Python / FastAPI]',
    [node('web', 'Aplikacja webowa', 'Kontener', '', CON), node('panel', 'Panel pracownika', 'Kontener', '', CON),
     node('sb', 'Serwis SB', 'Kontener', '', CON)],
    [comp('api', 'API REST', 'konto, punkty, nagrody,<br/>kupony', 'Komponent: routery FastAPI'),
     comp('jobs', 'Procesy okresowe', 'bonus urodzinowy,<br/>wygasanie punktów', 'Komponent: harmonogram'),
     comp('cons', 'Konsument zdarzeń', 'ZamowienieOplacone,<br/>BiletZwrocony, inbox', 'Komponent: aio-pika')],
    [comp('konta', 'Konta klientów', 'rejestracja, JWT,<br/>skrót hasła'),
     comp('anon', 'Anonimizacja', 'usunięcie konta<br/>w ciągu 24 h'),
     comp('kup', 'Nagrody i kupony', 'wymiana, walidacja,<br/>wykorzystanie'),
     comp('pkt', 'Punkty i poziomy', 'naliczenie, korekta,<br/>punkty12M, poziom')],
    [comp('repo', 'Repozytoria', 'SQLAlchemy, transakcje', 'Komponent: infrastruktura'),
     comp('outbox', 'Publikator outbox', 'KontoUsuniete', 'Komponent: proces')],
    [node('db', 'Baza LO', 'PostgreSQL', '', DB, shape='cylinder'), node('mq', 'Broker', 'RabbitMQ', '', DB, shape='cylinder')],
    '''web -> api [label=" REST"]; panel -> api [label=" REST"]; sb -> api [label=" kupon [REST]"];
mq -> cons [label=" AMQP", constraint=false];
api -> konta; api -> anon; api -> kup; api -> pkt; cons -> pkt; jobs -> pkt; kup -> pkt [constraint=false]; anon -> konta [constraint=false];
konta -> repo; anon -> repo; kup -> repo; pkt -> repo;
repo -> db [label=" SQL"]; outbox -> db [label=" outbox", dir=back]; outbox -> mq [label=" AMQP"];
''', 'Baza LO')

# ---------------------------------------------------------------- C4 deployment
d = HEAD.replace('nodesep=0.35', 'nodesep=0.3')
NODE_C = '#5B6770'


def dnode(id, title, inner):
    return cluster(id, title, inner, color=NODE_C, style='rounded')


d += dnode('dev', 'Urządzenia użytkowników [przeglądarka]',
           same_rank(node('webc', 'Aplikacja webowa klienta', 'Kontener', 'komputer / telefon', CON),
                     node('mobc', 'Aplikacja kontrolera', 'Kontener', 'Zebra / telefon', CON),
                     node('panelc', 'Panel pracownika', 'Kontener', 'komputer', CON)))
vpc = same_rank(node('alb', 'Application Load Balancer', 'Węzeł: podsieć publiczna', 'TLS (ACM),<br/>/api/rs, /api/sb, /api/lo', NODE_C))
vpc += dnode('ecs', 'Amazon ECS / AWS Fargate [podsieci prywatne, min. 2 AZ]',
             same_rank(node('rs', 'Serwis RS', 'Kontener', '2–4 zadania<br/>0,5 vCPU / 1 GB', CON),
                       node('sb', 'Serwis SB', 'Kontener', '2–6 zadań<br/>1 vCPU / 2 GB', CON),
                       node('lo', 'Serwis LO', 'Kontener', '2–4 zadania<br/>0,5 vCPU / 1 GB', CON)))
vpc += dnode('data', 'Usługi zarządzane [podsieci prywatne]',
             same_rank(node('rds', 'RDS PostgreSQL', 'Węzeł: db.m7g.large, Multi-AZ', 'bazy RS, SB, LO<br/>primary + standby', DB, shape='cylinder'),
                       node('mq', 'Amazon MQ', 'Węzeł: RabbitMQ, 3 × mq.m7g.large', 'kolejki quorum<br/>w 3 AZ', DB, shape='cylinder')))
aws = node('cf', 'CloudFront + S3', 'Węzeł: CDN, prywatny bucket (OAC)', 'pliki statyczne<br/>trzech aplikacji', NODE_C)
aws += dnode('vpc', 'VPC', vpc)
aws += node('ops', 'CloudWatch, Secrets Manager', 'Węzeł: usługi AWS', 'logi, metryki, alarmy, sekrety', NODE_C)
aws += '{rank=same; cf; alb}\n'
d += dnode('aws', 'AWS eu-central-1 (Frankfurt)', aws)
d += same_rank(node('stripe', 'Stripe', 'System zewn.', '', EXT), node('smtp', 'Serwer poczty', 'System zewn.', '', EXT),
               node('tmdb', 'TMDB API', 'System zewn.', '', EXT))
d += '''webc -> cf [label=" pliki aplikacji\\n [HTTPS]", ltail=cluster_dev]; webc -> alb [label=" API [HTTPS]", ltail=cluster_dev];
rds -> ops [style=invis]; mq -> ops [style=invis];
alb -> sb [label=" HTTP", lhead=cluster_ecs];
sb -> rds [label=" SQL/TLS", ltail=cluster_ecs]; sb -> mq [label=" AMQPS", ltail=cluster_ecs];
lo -> ops [label=" logi, sekrety", ltail=cluster_ecs, style=dashed, constraint=false];
ops -> smtp [style=invis];
sb -> stripe [label=" HTTPS"]; sb -> smtp [label=" SMTP/TLS"]; rs -> tmdb [label=" HTTPS"];
}'''
D['c4_wdrozenie'] = d


def main():
    for sub in ('src', 'png', 'svg'):
        (ROOT / sub).mkdir(exist_ok=True)
    for name, dot in D.items():
        # Graphviz nie trasuje etykiet na krawędziach z constraint=false (błąd routesplines) — użyj xlabel
        dot = re.sub(r'\[label=([^\]]*constraint=false[^\]]*)\]', r'[xlabel=\1]', dot)
        src = ROOT / 'src' / f'{name}.dot'
        src.write_text(dot, encoding='utf-8')
        subprocess.run(['dot', '-Tpng', '-Gdpi=250', str(src), '-o', str(ROOT / 'png' / f'{name}.png')], check=True)
        subprocess.run(['dot', '-Tsvg', str(src), '-o', str(ROOT / 'svg' / f'{name}.svg')], check=True)
        print('ok', name)


if __name__ == '__main__':
    main()
