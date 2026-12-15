# Etap II — definicja architektury

Dokument etapu: [Etap2_Absolute_Cinema.pdf](Etap2_Absolute_Cinema.pdf) (wersja edytowalna: [.docx](Etap2_Absolute_Cinema.docx)).

Architekturę opisano w notacji [C4](https://c4model.com/) — kontekst systemu, kontenery, komponenty aplikacji webowej klienta — oraz diagramem wdrożenia w AWS. Diagramy sekwencji przypadków użycia i modele encji znajdują się w dokumencie.

## Diagramy C4

### Poziom 1 — kontekst systemu

![C4 poziom 1](diagramy/png/c4_l1_kontekst.png)

### Poziom 2 — kontenery

Trzy aplikacje klienckie, trzy serwisy z własnymi bazami PostgreSQL i broker RabbitMQ. Aplikacje wywołują serwisy przez REST (ALB), serwisy wymieniają zdarzenia przez brokera.

![C4 poziom 2](diagramy/png/c4_l2_kontenery.png)

### Poziom 3 — komponenty aplikacji webowej klienta

Moduły widoków odpowiadają krokom zakupu i obsłudze konta; API serwisów wywołują przez typowanych klientów API. Serwisy backendowe mają wspólną strukturę warstwową opisaną w dokumencie (p. 5.3.2).

![C4 poziom 3](diagramy/png/c4_l3_web_klienta.png)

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
