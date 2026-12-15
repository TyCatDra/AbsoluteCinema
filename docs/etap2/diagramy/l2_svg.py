"""Diagram kontenerów C4 (poziom 2) rysowany ręcznie jako SVG — stały, czytelny układ.

Układ: osoby → aplikacje → brama API (ALB) → serwisy RS / LO / SB → bazy → szyna brokera.
Systemy zewnętrzne stoją przy serwisie, który z nich korzysta.
"""
from html import escape

PER = '#08427B'
CON = '#438DD5'
DB = '#2E6DA4'
EXT = '#7A7A7A'
GW = '#5B6770'
LINE = '#4a4a4a'
FONT = 'Liberation Sans, Arial, sans-serif'

W, H = 1240, 740
out = []


def text(x, y, s, size=14, weight='normal', anchor='middle', color='#222', halo=False):
    h = ' paint-order="stroke" stroke="white" stroke-width="5" stroke-linejoin="round"' if halo else ''
    out.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" font-weight="{weight}" '
               f'text-anchor="{anchor}" fill="{color}"{h}>{escape(s)}</text>')


def box(x, y, w, h, fill, title, kind, desc='', fc='white', rx=10):
    out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="#2b2b2b" stroke-width="0.8"/>')
    lines = [(title, 18, 'bold'), (f'[{kind}]', 13, 'normal')] + ([(desc, 14, 'normal')] if desc else [])
    total = sum(s + 5 for _, s, _ in lines) - 5
    cy = y + (h - total) / 2
    for s, size, weight in lines:
        cy += size
        text(x + w / 2, cy - 2, s, size, weight, color=fc)
        cy += 5


def cylinder(x, y, w, h, title, kind, desc=''):
    e = 9
    out.append(f'<path d="M{x},{y + e} A{w / 2},{e} 0 0 1 {x + w},{y + e} L{x + w},{y + h - e} A{w / 2},{e} 0 0 1 {x},{y + h - e} Z" '
               f'fill="{DB}" stroke="#2b2b2b" stroke-width="0.8"/>')
    out.append(f'<path d="M{x},{y + e} A{w / 2},{e} 0 0 0 {x + w},{y + e}" fill="none" stroke="#2b2b2b" stroke-width="0.8"/>')
    lines = [(title, 17, 'bold'), (f'[{kind}]', 13, 'normal')] + ([(desc, 14, 'normal')] if desc else [])
    cy = y + e + 8
    for s, size, weight in lines:
        cy += size
        text(x + w / 2, cy - 2, s, size, weight, color='white')
        cy += 4


def arrow(points, both=False, dashed=False):
    d = 'M' + ' L'.join(f'{px},{py}' for px, py in points)
    extra = ' marker-start="url(#arr)"' if both else ''
    dash = ' stroke-dasharray="6,4"' if dashed else ''
    out.append(f'<path d="{d}" fill="none" stroke="{LINE}" stroke-width="1.6"{dash} marker-end="url(#arr)"{extra}/>')


out.append(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
out.append('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" '
           'orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="#4a4a4a"/></marker></defs>')
out.append(f'<rect width="{W}" height="{H}" fill="white"/>')

# granica systemu
out.append('<rect x="30" y="95" width="1020" height="545" rx="12" fill="none" stroke="#1168BD" stroke-width="1.6" stroke-dasharray="8,5"/>')
text(540, 117, 'Absolute Cinema [System]', 16, 'bold', color='#1168BD')

# osoby
box(30, 10, 170, 62, PER, 'Manager kina', 'Osoba')
box(210, 10, 170, 62, PER, 'Administrator', 'Osoba')
box(455, 10, 170, 62, PER, 'Klient', 'Osoba', 'komputer / telefon')
box(795, 10, 170, 62, PER, 'Kontroler', 'Osoba', 'Zebra / telefon')

# aplikacje
box(85, 130, 230, 86, CON, 'Panel pracownika', 'Kontener: React, SPA', 'repertuar, sale, nagrody')
box(425, 130, 230, 86, CON, 'Aplikacja klienta', 'Kontener: React, SPA', 'zakup, bilety, konto')
box(765, 130, 230, 86, CON, 'Aplikacja kontrolera', 'Kontener: React, PWA', 'skaner QR')

# brama API
box(380, 262, 320, 56, GW, 'Brama API', 'AWS ALB: /api/rs, /api/lo, /api/sb')

# serwisy
box(90, 362, 220, 74, CON, 'Serwis RS', 'Kontener: Python / FastAPI', 'repertuar i sale')
box(430, 362, 220, 74, CON, 'Serwis LO', 'Kontener: Python / FastAPI', 'program lojalnościowy')
box(770, 362, 220, 74, CON, 'Serwis SB', 'Kontener: Python / FastAPI', 'sprzedaż i bilety')

# bazy
cylinder(105, 480, 110, 74, 'Baza RS', 'PostgreSQL')
cylinder(445, 480, 110, 74, 'Baza LO', 'PostgreSQL')
cylinder(785, 480, 110, 74, 'Baza SB', 'PostgreSQL')

# szyna brokera
box(250, 582, 720, 46, DB, 'Broker zdarzeń', 'RabbitMQ: trwałe kolejki quorum, DLQ')

# systemy zewnętrzne
box(40, 662, 160, 60, EXT, 'TMDB API', 'System zewn.')
box(1080, 362, 150, 74, EXT, 'Stripe', 'System zewn.', 'płatności')
box(1080, 480, 150, 74, EXT, 'Serwer poczty', 'System zewn.', 'SMTP')

# osoby → aplikacje
arrow([(115, 72), (170, 130)])
arrow([(295, 72), (240, 130)])
arrow([(540, 72), (540, 130)])
arrow([(880, 72), (880, 130)])

# aplikacje → brama → serwisy
arrow([(200, 216), (430, 262)])
arrow([(540, 216), (540, 262)])
arrow([(880, 216), (650, 262)])
text(548, 244, 'REST / HTTPS', 14, anchor='start', halo=True)
arrow([(450, 318), (200, 362)])
arrow([(540, 318), (540, 362)])
arrow([(630, 318), (880, 362)])
text(305, 345, '/api/rs', 14, halo=True)
text(548, 346, '/api/lo', 14, anchor='start', halo=True)
text(775, 345, '/api/sb', 14, halo=True)

# serwis ↔ serwis (REST)
arrow([(770, 399), (650, 399)])
text(710, 391, 'kupon', 14, halo=True)
arrow([(800, 436), (800, 460), (290, 460), (290, 436)])
text(700, 476, 'plan sali [REST]', 14, halo=True)

# serwisy → bazy
for x in (160, 500, 840):
    arrow([(x, 436), (x, 480)])

# serwisy ↔ broker
arrow([(270, 436), (270, 582)])
text(278, 545, 'seanse', 14, anchor='start', halo=True)
arrow([(610, 436), (610, 582)], both=True)
text(618, 528, '↑ zakupy, zwroty', 14, anchor='start', halo=True)
text(618, 546, '↓ usunięcie konta', 14, anchor='start', halo=True)
arrow([(940, 436), (940, 582)], both=True)
text(948, 528, '↓ zakupy, zwroty', 14, anchor='start', halo=True)
text(948, 546, '↑ seanse', 14, anchor='start', halo=True)

# integracje zewnętrzne
arrow([(990, 399), (1080, 399)], both=True)
text(1035, 390, 'HTTPS', 13, halo=True)
arrow([(990, 425), (1065, 425), (1065, 517), (1080, 517)])
text(1059, 475, 'SMTP', 13, anchor='end', halo=True)
arrow([(90, 410), (60, 410), (60, 662)])
text(68, 590, 'import', 13, anchor='start', halo=True)
text(68, 606, 'filmów', 13, anchor='start', halo=True)

# legenda
lx, ly = 250, 660
items = [(PER, 'Osoba'), (CON, 'Kontener'), (GW, 'Brama API'), (DB, 'Baza / broker'), (EXT, 'System zewnętrzny')]
x = lx
for c, t in items:
    out.append(f'<rect x="{x}" y="{ly}" width="18" height="14" fill="{c}"/>')
    text(x + 24, ly + 12, t, 13, anchor='start')
    x += 24 + len(t) * 7.4 + 22
text(lx, ly + 36, 'Serwis → własna baza: SQL. Serwisy ↔ broker: AMQP. Który serwis obsługuje którą aplikację — tabela kontenerów.', 13, anchor='start')

out.append('</svg>')


def svg():
    return '\n'.join(out)
