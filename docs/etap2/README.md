# Etap II — definicja architektury

Dokument etapu: [Etap2_Absolute_Cinema.pdf](Etap2_Absolute_Cinema.pdf) (wersja edytowalna: [.docx](Etap2_Absolute_Cinema.docx)).

Architekturę opisano w notacji [C4](https://c4model.com/) — od kontekstu systemu, przez kontenery, do komponentów — oraz diagramem wdrożenia w AWS. Diagramy sekwencji przypadków użycia i modele encji znajdują się w dokumencie.

## Diagramy C4

### Poziom 1 — kontekst systemu

![C4 poziom 1](diagramy/png/c4_l1_kontekst.png)

### Poziom 2 — kontenery

Trzy aplikacje klienckie, trzy serwisy z własnymi bazami PostgreSQL i broker RabbitMQ. Aplikacje wywołują serwisy przez REST (ALB), serwisy wymieniają zdarzenia przez brokera.

![C4 poziom 2](diagramy/png/c4_l2_kontenery.png)

### Poziom 3 — komponenty

| Kontener | Diagram |
|---|---|
| Aplikacja webowa klienta | ![web](diagramy/png/c4_l3_web_klienta.png) |
| Serwis SB — sprzedaż i bilety | ![SB](diagramy/png/c4_l3_sb.png) |
| Serwis RS — repertuar i sale | ![RS](diagramy/png/c4_l3_rs.png) |
| Serwis LO — program lojalnościowy | ![LO](diagramy/png/c4_l3_lo.png) |

### Wdrożenie (AWS eu-central-1)

![C4 wdrożenie](diagramy/png/c4_wdrozenie.png)

## Generowanie diagramów

Źródłem diagramów jest [`diagramy/generate.py`](diagramy/generate.py). Skrypt zapisuje pliki `.dot` do `diagramy/src/` i renderuje je do `diagramy/png/` (250 dpi) oraz `diagramy/svg/`.

```bash
# wymagany Graphviz (np. apt install graphviz) i czcionka Liberation Sans
python3 docs/etap2/diagramy/generate.py
```

Kolory elementów:

| Kolor | Element |
|---|---|
| ciemnoniebieski `#08427B` | osoba |
| niebieski `#438DD5` | kontener aplikacyjny |
| jasnoniebieski `#85BBF0` | komponent |
| stalowy `#2E6DA4` | baza danych / broker |
| szary `#7A7A7A` | system zewnętrzny |
| grafitowy `#5B6770` | węzeł wdrożeniowy (AWS) |
