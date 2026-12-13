# Carnets de Miembro MMM / MMM Membership Cards

Tools for making church membership ID cards (CR80, 3.375 x 2.125 in) for Iglesia Movimiento Misionero Mundial churches.

**No member data is in this repo.** Each church keeps its real `Membresía Database.xlsx` and `Fotos` folder in its own OneDrive, shared only with specific people on the team. Never add those files here.

## How it works

1. A member fills the church's Microsoft Form (QR code or staff iPad).
2. Power Automate adds a row to the church's `Membresía Database.xlsx` with the member number (e.g. MMM207-0001) and status *Pendiente*.
3. Staff set status to *Aprobado* and save the photo in `Fotos` named with the member number (`MMM207-0001.jpg`).
4. Open `Hacer Carnets.html` in Chrome or Edge, choose the Excel and the `Fotos` folder, tick members, print. Everything runs offline in the browser; nothing is uploaded.
5. Status *Carnet impreso*, then *Entregado*.

**Team guide (step by step, for staff):** [docs/Team Guide - Step by step.pdf](docs/Team%20Guide%20-%20Step%20by%20step.pdf)

## What's here

| Path | What it is |
|---|---|
| `Hacer Carnets.html` | The card maker (one offline file). Church name, address, phone and pastor come from the Excel's **Iglesia** tab. |
| `kit-nueva-iglesia/` | Starter kit for a new church: empty Excel template (sample row ABC-0000 is fake), logo, and `LEEME` with step-by-step setup (folder, form, flow, QR, sharing). |
| `tools/` | Python scripts used to build the above (Pillow, openpyxl). |

## Pastor signature

The card maker here has **no signature built in**. Put the pastor's signature as `FIRMA.png` (transparent background) in the church's `Fotos` folder; the card maker uses it automatically. Keep signatures out of this repo.

## Rebuilding the card maker

```
python tools/build_carnets.py tools "Hacer Carnets.html"
```
(expects `tools/carnets_template.html` and `tools/out/card_assets/` — copy `tools/card_assets` to `tools/out/card_assets` first.)

`tools/make_card_bg.py` draws the card background (NYC skyline, flag, Brooklyn Bridge, NY seal); it needs a source image with the NY seal, see the code.
