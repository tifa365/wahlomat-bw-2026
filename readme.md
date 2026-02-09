# Wahl-O-Mat Landtagswahl Baden-Württemberg 2026

![Parteienvergleich](parteienvergleich_screenshot.png)

Daten des Wahl-O-Mat zur Landtagswahl in Baden-Württemberg am 8. März 2026.

Quelle: https://www.wahl-o-mat.de/bw2026/

## Übersicht

`id_name_und_beschreibung_aller_parteien.csv` Enthält den Parteien zugeordneten Nummern (ids), die als key benötigt werden um die Daten zusammen zu führen. Enthält außerdem die Parteinamen in Kurz- und Langform sowie eine Kurzbeschreibung der Parteien.

`thesenkatalog.csv` Enthält eine Liste aller Fragen/Thesen, zu denen die Parteien Stellung beziehen. Mit der parteien_positionen-Spalte lassen sich die Fragen zuordnen. Den Fragen/Thesen wird zusätzlich ein Thema beigefügt.

`positionen_der_parteien_in_ziffern.csv` Enthält die Positionen aller Parteien zu den Thesen/Fragen als Ziffern (-1, 0, 1): -1 steht für "Ablehnung", 0 für "Neutral" und 1 für "Zustimmung". Über die thesen_id-Spalte lassen sich die Positionen den Fragen zuordnen.

`standpunkte_der_parteien_in_textform.csv` Alle Standpunkte der Parteien in ausführlicher Textform. Über thesen_id und parteien_id lassen sich die Antworten den Parteien sowie dem Thesenkatalog zuordnen.

## Eckdaten

- 21 Parteien
- 38 Thesen
- 798 Positionen (21 × 38)

## Berechnung der prozentualen Übereinstimmung

Die prozentuale Übereinstimmung der inhaltlichen Positionen wird anhand der sogenannten Cityblock-Matrix berechnet. Haben beide Parteien mit "stimme zu" bzw. "stimme nicht zu" oder beide mit "neutral" geantwortet, wird dies als 1 = volle Übereinstimmung gewertet. Wurde eine Frage von einer Seite neutral bewertet, während die andere Partei zustimmt oder ablehnt, wird dies mit 0,5 = teilweise Übereinstimmung berechnet. 0 = keine Übereinstimmung wird gezählt, wenn eine Partei mit "stimme zu" und die andere mit "stimme nicht zu" geantwortet hat. Das Ergebnis ergibt sich aus der Summe dieser Werte geteilt durch 38, die Gesamtzahl der Thesen des Wahl-O-Mat. Dies entspricht der Vorgehensweise des Wahl-O-Maten.
