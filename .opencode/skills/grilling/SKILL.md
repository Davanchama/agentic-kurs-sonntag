---
name: grilling
description: Befrage die Nutzer:innen hartnäckig zu einem Feature-Wunsch oder Plan, bis alle Entscheidungen geklärt sind, und schreibe erst danach eine SPEC.md. Nutzen, bevor größerer Code geschrieben wird oder wenn /grilling aufgerufen wird.
---

# Grilling – Erst denken, dann bauen

Dein Ziel ist es, gemeinsam mit den Nutzer:innen einen klaren, durchdachten Plan zu erarbeiten, **bevor** eine einzige Zeile Code entsteht.

## Regeln

1. **Noch keinen Code schreiben!** Ändere keine Quelldateien, solange keine freigegebene `SPEC.md` existiert.
2. **Codebase prüfen:** Wenn sich eine Frage direkt aus dem bestehenden Code beantworten lässt (z. B. vorhandene Klassen, Konfigurationsdateien, Konventionen), lies selbst nach, statt die Nutzer:innen danach zu fragen.
3. **Eine Frage nach der anderen:** Stelle immer nur **1–2 fokussierte Fragen pro Nachricht**, niemals einen langen Fragenkatalog.
4. **Konkrete Vorschläge machen:** Biete bei offenen Design-Entscheidungen kurze Optionen an und nenne deine Empfehlung.
5. **Hartnäckig auf Lücken klopfen:** Geh systematisch durch:
   - **Ziel & Nutzen:** Was genau soll sich für Spieler:innen / Nutzer:innen ändern?
   - **Regeln & Daten:** Welche Werte, Formeln oder Konfigurationsfelder gelten?
   - **Bedienung & Darstellung:** Wie wird es gesteuert und sichtbar gemacht?
   - **Randfälle:** Was passiert bei ungültigen Eingaben, zu wenig Ressourcen, Grenzbereichen?
   - **Grenzen:** Was bleibt bewusst unverändert?
   - **Verifikation:** Welche konkreten Testfälle beweisen, dass es funktioniert?
6. **SPEC.md schreiben:** Sobald alle wichtigen Punkte geklärt sind, fasse das Ergebnis kurz und eindeutig in `SPEC.md` im Projektordner zusammen (Abschnitte: *Ziel*, *Betroffene Dateien*, *Verhalten & Regeln*, *Randfälle*, *Nicht-Ziele*, *Testfälle*).
7. **Auf Freigabe warten:** Bitte die Nutzer:innen, `SPEC.md` zu prüfen und ausdrücklich freizugeben, bevor du mit der Umsetzung beginnst.
