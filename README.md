# Agentic Coding – Sonntag

# ⬇️ Zuerst: ZIP herunterladen!

## Oben rechts auf den grünen Button **`<> Code`** → **`Download ZIP`** klicken → ZIP **entpacken**.

---

*Gestern schon dabei gewesen? Dann seid ihr eingerichtet, weiter mit Schritt 3.*

## 1. Programme installieren

1. **VS Code** (Editor): [code.visualstudio.com/download](https://code.visualstudio.com/download)
2. **uv** (Python & Pakete): [docs.astral.sh/uv/getting-started/installation](https://docs.astral.sh/uv/getting-started/installation/)
3. **OpenCode** (Coding-Agent): [opencode.ai/download](https://opencode.ai/download)

## 2. `opencode.json` ablegen

Die Datei bekommt ihr von uns. In den **Downloads**-Ordner speichern, dann im Terminal:

- **Windows (PowerShell):** `mkdir -Force ~\.config\opencode; cp ~\Downloads\opencode.json ~\.config\opencode\`
- **macOS / Linux:** `mkdir -p ~/.config/opencode && cp ~/Downloads/opencode.json ~/.config/opencode/`

> `opencode.json` enthält den Kurs-API-Key: **nicht** weitergeben oder hochladen.

## 3. Schnelltest

Im entpackten Ordner:

```bash
uv run main.py
opencode
```

Startet beides ohne Fehler (das Spiel öffnet ein Fenster), seid ihr bereit.

**Fehler beim Installieren?** → `uv python pin 3.13`, dann nochmal `uv run main.py`.
