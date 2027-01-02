"""Öffentliches Themenregister. Nummern ohne Präfix gehören zu SolidCraft."""
from html import escape
import json

REPOS = {'SC': 'tangency-labs/solidcraft', 'SX': 'tangency-labs/scx',
         'FC': 'tangency-labs/fieldcraft', 'CA': 'NeoTech/Camcraft',
         'PC': 'tangency-labs/pcbcraft'}

# Thema | öffentlicher Inhalt | Sammelissues | eigene Einzelissues
STUDIEN = """PMI und MBE im Entwurf|Fokus, Teilauswahl, Reparatur und Revisionswechsel beim Export|18275|
FreeCAD, STEP und BREP laden|Platzierung und Einheiten beim Öffnen, Text-BREP prüfen|4553|44646
Direktmodellierung|Bohrungsachsen und Material nach Verschieben und Heilen im STEP-Rundlauf|37825|SX:3485
Generative Konstruktion|36 Profilvarianten, zwei Lastfälle und editierbare Übernahme||44971
Skizzendiagnose|Maßänderung, Drehung, räumlicher Abstand und Schnittvorschau||44694 44708 44754-44756
Konstruktionsabsicht beim Neuaufbau|Sitzflächen und Bezug auf das richtige Dokument|39267|
Große Baugruppen|Teilweise laden, messen und auswählen||
Kinematik und Gelenkgetriebe|Vom Gerüst zum Mechanismus und zur Bahnvorgabe||44939 44942
PDM und Änderungen|Freigabestand und Zuordnung bei neuer Geometrie||
Publizierte Schnittstellen|Bezüge weitergeben und Bauteile tauschen||44937
Top-down und Varianten|Regelziel, Grenzwerte und Stücklisten vergleichen||44983 44999-45000
Fertigungsgerechte Konstruktion|Bohrspitze, Werkzeugzugang, Pulver und Ausnahmen||44835 44841 45010 45016 45085
Fieldcraft · CAD-Änderungen|Kontaktpaare, Lastbezüge und Referenzwerte|FC:1792|FC:2283-2285
Fieldcraft · Netzkonvergenz|Netzqualität und Vergleich von Verfeinerungsstufen|FC:1792|FC:2286-2288
Fieldcraft · Vorspannung und Kontakt|Reibung, Schrauben und Gleitweg|FC:1792|FC:2291-2294
Fieldcraft · Messdaten|Messdaten und Modellvalidierung|FC:1792|FC:2295-2298
Fieldcraft · Lastfolgen|Gleichgewicht, Impuls, Wiederbelastung und Rainflow|FC:1792|FC:2299-2302
3D-Ansicht und Navigation|Licht, Drehpunkt, Rollbewegung, Look At und Skizzenschnitt||36351 37912 37935 38903-38905 40301 41450 41452
Auswahlfelder|Einheitliche Bezugstypen, Vorauswahl, Punkte und Kanten|39314|39315-39321 40242 40243
Topologienamen · SolidCraft|Frühere Auswahl, Bezug nach einem Schnitt im STEP-Export und Ecken im Chat|39267 18275|43281 43288 43290
SCX · Geometrische Grenztests|531 Prozesse mit Kontrollen und Wiederholungen zu Flächenkurven, Ringnut, Vernähen, Historie und Feldern|SX:704|SX:2383 SX:2385-2387 SX:2391-2392
SCX · Sweep und Verrundung|8 Sweeps mit geteilten Wänden und 36 Messungen zum vorzeitigen Abbruch der Näherung am Kugelrand. Zwei bestehende Sammelissues ergänzt.|SX:2250 SX:2245|
SCX · Änderungshistorie|Geltungsbereich der Kennungen, Löschen vor dem Speichern und ungültige Teilstücke||SX:2374-2376
Bedienwege für Commands|246 Befehle aus 406 Issues und 352 PRs, Dialoge und interaktive Prüfungen|33311|44717 44719 44722-44728 44730 44731 44733-44735
CAD-Vergleich und späte Änderungen|Verweise bei Dateitausch und Mustern, Zeichnungsstände und Ausgabe je Bauteil|39267|39268-39272
Codeprüfung|Fehler bei Befehlen, Dateiverarbeitung, Werkzeugen und Dokumentation||39367-39377 39381 39383-39391 39393-39414 39416
Engineering Review|Baugruppen, Lieferantendaten, Vergleich und Übergabe von Befunden|36614|36650-36653 36919 36921 36854
Farben und Darstellung|Flächenfarben bei Modelländerungen, Markierungen und gemischte Darstellung||36375 36401 36863 36879 37692 37715 37843-37846
FCStd-Import|Verborgene Zwischenformen und Ladezeit großer Modelle||
Fieldcraft|Kontakte, Lastfälle, Festigkeit, Nachweise und Ergebnisvergleich|FC:1792|FC:1779-1791 FC:1849 FC:1876-1885 FC:1887 FC:1889-1891 37879
Fieldcraft · UI-Texte und Feldhilfe|Leitfaden für Beiträge und Bedingungen für Temperatur und Druck||FC:1915 FC:1918
Fieldcraft · Technische Zeichen|Minuszeichen, Durchmesser und Skalierung von Legendengrenzen||FC:1916-1917 FC:1919-1921
Fieldcraft · Analytische Ergebnisprüfung|36 Prüffälle und acht ausgeführte Modelle für unabhängige Vergleiche vor und nach der Rechnung|FC:1792|FC:2052-2061
Fieldcraft · Solver und Ergebnisaustausch|Zeitachsen in PVD, ungültige VTU-Werte, OpenFOAM-Einheiten, Partitionen und Netzstand|FC:1792|FC:1910-1913
Fieldcraft · Schnitt und Ergebnisansichten|Schnitte, Blickrichtung, Messung im Schnitt, Darstellung, Vergleich zweier Ergebnisse und Animationsexport|FC:1792|FC:1959-1971
Fieldcraft · Solver- und Dateiformate|Konvertierungsbericht, LS-DYNA, MSH, VTU, PVTU, VTK, Phasen, Knotenzuordnung, CGNS und MED|FC:1792|FC:1972 FC:1974-1983
Fieldcraft · Gekoppelte Physik|Wandleistung, Lastübertragung, Eigenmoden, Wärme und Elektromagnetik|FC:1792|FC:1888 FC:1904-1905
Fieldcraft · Betriebsfestigkeit|Rainflow, Miner, Weibull und Mehrkanallasten|FC:1792|FC:1886 FC:1900-1902
3D-Kurven und Flächen|Kurven erzeugen und prüfen, Flächen aufbauen und verbinden|40208|40197-40207 36473
Linienzüge in Skizzen|Geraden, Tangentialbögen und Übergänge im fortlaufenden Zeichnen||41399 41400
JT, PRC, QIF und STEP-XML|Modell- und Messdatenaustausch, Struktur und Prüfung|36614 13736|36631 36646-36648 37706 39235 39236
Measure · Bezüge und Ablesen|Abstände, Winkel und Flächen am Modell zeigen, Versatz entlang eines gewählten Rahmens und behaltene Messungen|39276|44920 44921 44972 44973
Baugruppen · Montagewege|Drehen durch eine Öffnung, Zeitfenster beim Einbau, Abstützung und Bearbeitung im eingebauten Zustand||44138 44140 44141 44143
Newton · Antrieb|Wirksame Gelenkwerte und Auslegung von Motor und Versorgung über einen Zyklus||44183 44185
Fieldcraft · Newton|Impuls starrer Wände und Lastverläufe auf anderem Zeitraster|FC:1792|FC:2179-2180
Inspect|Modelle prüfen und vergleichen, Abweichungen und Analyseergebnisse nutzen|39276|39277 39278 39280-39291 36508-36510 37710 37750 38920 40930
Messen|Einzelobjekte und Bezugsgruppen, Fangpunkte, abgeleitete Geometrie und Messanzeigen|39276|42209 41441 41443 41444 37717-37720 37731 37732 37739 37701
Konstruktionsgeometrie|Bezugselemente und parametrierbare Grundkörper||36615 36618-36622
Maschinenelemente|Mechanische Bauteile auslegen und prüfen|36614|36655-36659 36661-36663 37696
Normen je Dokument|Standards, Einheiten, Zeichnungen und Toleranzvorgaben|40773|40774-40781
Benutzeroberfläche|Bedienelemente, Rückmeldungen, Kontrast und Tastaturbedienung|39161|39149-39151 39153-39159
UI-Texte und Hilfen|Großschreibung, verständliche Hinweise und konsistente englische Begriffe|39161|41358 41397 41421 41422 41428 38913 36466 38195
PMI · Abdeckung der Normregeln|Fehlende Prüfungen schon vor dem ersten Versionsvergleich erkennen|18275|42876
PMI · Darstellung|Ansichten, Anmerkungen, Hinweislinien und Zeichnungsableitung|18275|36554 36559 36560 36566 39544 39568
PMI · Benennung|PMI als Oberbegriff für Modellanmerkungen|18275|38801
MBE und OMI · Zuordnung von Messwerten|25 Arbeitspakete zu Prüfplanung, Messläufen und Einbaupfaden. Die Quote zählt die beiden neuen SCX-Issues.|SX:436|SX:876 SX:889
FieldCraft · Simulationsdisziplinen und gekoppelte Studien|Mechanische und mechatronische Disziplinen, Kopplungen und Fit-Gap|FC:2431|FC:2432-2444
MBD · Normregeln, Merkmalsmodell, Bedienung und Konformitätsprüfungen|30 Regelkarten, 23 Prüffälle und 11 Kommentarziele. Die Quote rechts zählt das neu angelegte Issue.|18275 SX:436 FC:1792|42237
PMI · Prüfabläufe|Einzelstudien zu Prüfmerkmalen, Maßketten und Auswertung|18275|36627-36630 36649
PMI · Regeln und Beratung|Toleranzzonen, Bezüge, Normprofile und Rückmeldungen|18275|36548-36553 36555 36556 36558 36625 36626
PMI · STEP|Toleranzen, Bezug und Bauteilzuordnung beim Austausch|18275 13736|36561 36562 36564 36565 38932-38934
Render · Produktfoto bis Animation|Reflexe und Lichtformer, HDR mit Export, Kamera, Aufstellung, Materialien, Textursätze, Relief, Transparenz, Ausgabe, Bewegung und Shader-Animation|29681|45621-45625 45633 45646-45651 45653 45656 45677 45679-45682
Reverse Engineering|Aus STEP und Netzen wieder editierbare Geometrie und Historie ableiten|37825|37754-37756 37826-37831 37833-37836 39293-39296 39298
Rippen und Stege|Endbedingungen, Wandaufbau und Ecken||36490-36498 36517 36518 36666-36672
Verrundung und Formteile|Übergänge, Formschrägen und Fertigungsgeometrie||36397 36419 36462 36557 36768 37693-37695
Schnittanalyse|Schnittebenen, Ausrichtung, Bearbeitung und Schnittdarstellung|39276|36392 37678 37679 37734 40153 40154 40895 40896
Schwerpunkt und Trägheit|Trägheit, Masse und Querschnittswerte|39276|36623 37691 37735
SCX · Prototypen und Feldmodelle|Fünf Studien zu Körperkopien, Abstandsschranken, Grafikprozessoren, gespeicherten Vorschauen und bewegten Bauteilen|SX:172|SX:969 SX:971
SCX · Prüfinfrastruktur|Zwölf Werkzeuge geprüft. Rollen, Aufzeichnungen, Messwerte, Reduktion, Topologie, Abhängigkeiten und Durchsatz||SX:995 SX:996 SX:1004 SX:1005 SX:1034 SX:1036-1038
SCX · Diagnose und Modellhistorie|Fehlerort im CADIR-Modell und Herkunft geteilter Flächen nach dem Zusammenführen|SX:175|SX:1021 SX:1022
SCX · Zahnradparameter|Zuständigkeit für gespeicherte Zahnradparameter und erneute Erzeugung beim Ändern der Bohrung||SX:1025
SCX · Numerik und Topologie|Sechs Prüffälle zu Nullstellen, Orientierung, Differenz, Verschweißen, Offset und Masseneigenschaften|SX:175 SX:704|
SCX · Grenzmodelle|2.148 Prüfungen der ersten Runde und sieben weitere Ursachen der zweiten Runde|SX:635|SX:636-658 SX:738-744
SCX · Austausch und PMI|Geometrie, Kennungen, Toleranzen und Austauschformate|SX:436|SX:417-435 SX:560-562
SCX · Robustheit und Austausch|166 Parameterkombinationen und drei IGES-Proben zu Maßstab, Naht und Netz|SX:704|SX:694 SX:698 SX:700-703
SCX · Flächenverrundung|Zwei oder drei Flächen ohne gemeinsame Kante||SX:610 SX:669
SCX · Toleranzrechnung|Toleranzketten, Geometrie und Rechenverfahren|SX:526|SX:521-525
STEP AP242 · Prüfungen über mehrere Datensätze|Konflikte bei Unsicherheit, Zielkennungen und Toleranzzonen editionsgenau prüfen|13736|42895
PMI · Messstudien|Messgerät und Kalibrierung dem richtigen Prüflauf zuordnen|18275|42896
STEP AP242 · Messwerte in XML|Prüfergebnis, Bezug zur Messung und Wechsel zwischen eingebetteten und referenzierten Werten|13736|42873
SCX · STEP-Datenerhalt|Bemaßungsnorm, getrennte Produktkennungen und Bezüge zwischen Netz und exakter Geometrie|SX:436|SX:2344-2346
SCX · Externe QIF-Messbezüge|Durchmesser und Position am richtigen Prüfmerkmal im zugelieferten Plan prüfen|SX:436|SX:2334
SCX · QIF-Prüfpläne|Regelherkunft und Betriebsmittel je Prüfmethode durch Änderungen verfolgen|SX:436|SX:1987
STEP AP242 · Austausch mit SCX|Editionen 1–4, Geometrie, PMI, XML, Lieferpakete und QIF nach Bearbeitung und erneutem Einlesen|13736 SX:436|42346 42351 42353 42355 42357-42362 42366-42371 42373 SX:929 SX:931-933 SX:935-941 SX:1023 SX:1024
STEP AP242 · Editionen 1–4|Schemaabdeckung, Dokumente, Baugruppen und Vorkommen|13736 SX:436|40821 41641-41643 SX:721 SX:722
STEP · Export|Ausgabeedition, Exportumfang und Verlustbericht|13736|36633 36642 39234 40822 40826
STEP · Import|Verluste an 18 Beispieldateien und Rückmeldung beim Einlesen|13736|39233 39239 40820 40823-40825
STEP · Kennungen und Struktur|Bauteile, Revisionen, dauerhafte IDs und Modellhistorie|13736|36632 36634-36637 36639-36641 36643 36644
Maßtoleranzen|Toleranzen an Maßen erfassen und darstellen|18275|39134
Toleranzanalyse · Bedienung|Ketten zusammenstellen, Einflüsse prüfen und Ergebnisse erklären|36583|36587 36590 36603-36606 36611 36612 40190
Toleranzanalyse · Rechenverfahren|Grenzfälle, statistische Annahmen und erforderliche Verstellwege|36583|36586 36588 36591-36593 36599-36601 36609 36610
Verschieben und Ausrichten|Bezugssysteme, Drehung, Fangverhalten und Platzierung||37728 37736-37738 39475 39481 40625 40872 41464 41465 40987
Zeichen und Begriffe|Minus, Multiplikation, Maße und einheitliche Schreibweise|40330|36515 40331-40335 41423
Zeichnungen|Ansichten und Bemaßung auf dem Blatt||37702-37705
Ziehgriffe|Maße, Muster und Bearbeitung direkt am Modell|41259|41195 41260-41270"""


def ids(feld):
    for token in feld.split():
        prefix, _, n = token.rpartition(':')
        start, _, end = n.partition('-')
        for nr in range(int(start), int(end or start) + 1):
            yield (prefix or 'SC', nr)


def link(key, titel=''):
    p, nr = key
    text = ('' if p == 'SC' else p + ' ') + '#' + str(nr)
    return f'<a href="https://github.com/{REPOS[p]}/issues/{nr}">{text}</a>' + (' ' + escape(titel) if titel else '')


def erledigt(issue):
    return issue.get('state') == 'CLOSED' and issue.get('stateReason') == 'COMPLETED'


def quote(keys, daten):
    if not keys:
        return '–'
    if any(k not in daten or (daten[k]['state'] == 'CLOSED' and not daten[k].get('stateReason')) for k in keys):
        return 'Stand fehlt'
    n = sum(erledigt(daten[k]) for k in keys)
    pct = round(100 * n / len(keys), 1)
    zahl = f'{pct:g}'.replace('.', ',')
    return f'<b>{zahl} %</b> ({n}/{len(keys)})<span class="sb-prog"><i style="width:{pct}%"></i></span>'


def forschungsabschnitt():
    stand = json.load(open('issues2.json'))
    daten = {(p, i['number']): i for p, repo in REPOS.items()
             for status in ('open', 'closed') for i in stand.get(repo + '|' + status, [])}
    alle, sammler, zeilen = set(), set(), []
    for zeile in sorted(STUDIEN.splitlines(), key=str.casefold):
        thema, inhalt, haupt, einzel = zeile.split('|')
        keys = list(ids(einzel))
        index = list(ids(haupt))
        sammler.update(index)
        if alle.intersection(keys) or len(set(keys)) != len(keys):
            raise ValueError('Doppelt erfasst in ' + thema)
        alle.update(keys)
        links = ' · '.join(link(k) for k in index) or '–'
        if thema == "Topologienamen · SolidCraft":
            links += ' · <a href="https://github.com/tangency-labs/solidcraft/issues/23#issuecomment-8160604000">Spiegelbohrungen</a> · <a href="https://github.com/tangency-labs/solidcraft/issues/39270#issuecomment-8160309934">Drei Bezugsebenen</a>'
        if thema == "SCX · Änderungshistorie":
            links = '<a href="https://github.com/tangency-labs/scx/issues/2376#issuecomment-8160443908">Gemeinsame Abnahme</a>'
        if thema == "SCX · Numerik und Topologie":
            links += ' · <a href="https://github.com/tangency-labs/scx/issues/175#issuecomment-8125410297">Wurzeln und Schalen</a> · <a href="https://github.com/tangency-labs/scx/issues/704#issuecomment-8125413756">Modelloperationen</a> · <a href="https://github.com/tangency-labs/scx/pull/913">Platte</a>'
        if thema == "STEP AP242 · Austausch mit SCX":
            links += ' · <a href="https://github.com/tangency-labs/solidcraft/issues/42353#issuecomment-8150065526">Fünf Gegenproben beim Kernelwechsel</a> · <a href="https://github.com/tangency-labs/solidcraft/issues/42357">Struktur nach Bearbeitung</a> · <a href="https://github.com/tangency-labs/solidcraft/issues/36646">Externe Ziele</a>'
        if thema.startswith("MBE und OMI ·"):
            belege = [
                ("SolidCraft · Nominalpfad, Istteil und Plan", "https://github.com/tangency-labs/solidcraft/issues/36631#issuecomment-8036958473"),
                ("SolidCraft · Gemessene Anfangsform", "https://github.com/tangency-labs/solidcraft/issues/23622#issuecomment-7994358517"),
                ("SCX · Messsatz und Einbaupfad", "https://github.com/tangency-labs/scx/issues/436#issuecomment-8121010193"),
                ("SolidCraft · Fehlender Prüfpunkt im QIF-Plan", "https://github.com/tangency-labs/solidcraft/issues/36631"),
                ("SolidCraft · Vertauschte Einbaupositionen", "https://github.com/tangency-labs/solidcraft/issues/36633"),
                ("SolidCraft · Eine Bohrung und zwei Prüfungen", "https://github.com/tangency-labs/solidcraft/issues/39236#issuecomment-8122548452"),
                ("SCX · Plan oder Planinstanz je Messsatz", "https://github.com/tangency-labs/scx/issues/876"),
                ("SolidCraft · Wiederholungen", "https://github.com/tangency-labs/solidcraft/issues/36631#issuecomment-8119365927"),
                ("Camcraft · Tastkugel und Kontaktpunkt", "https://github.com/NeoTech/Camcraft/issues/7728#issuecomment-8119371276"),
                ("FieldCraft · Messrichtung, Vorzeichen und Gewichtung", "https://github.com/tangency-labs/fieldcraft/issues/1786#issuecomment-8119364613"),
            ]
            links += f'<details><summary>{len(belege)} Nachweise</summary><ul>' + ''.join(
                f'<li><a href="{escape(url)}" target="_blank" rel="noopener">{escape(name)}</a></li>'
                for name, url in belege) + '</ul></details>'
        if thema.startswith("MBD ·"):
            belege = [["Profilmitte und äußere Grenze","https://github.com/tangency-labs/solidcraft/issues/36558#issuecomment-8119580094"],["Merkmalsidentität und Sollversion","https://github.com/tangency-labs/solidcraft/issues/36555#issuecomment-7989798679"],["Freigegebene Ansichten und Arbeitsfilter","https://github.com/tangency-labs/solidcraft/issues/36554#issuecomment-8043767145"],["Neue Bezugsauswertung auf unveränderten Messpunkten","https://github.com/tangency-labs/solidcraft/issues/36643#issuecomment-8036824324"],["Dokument- und Referenzkette bei fehlender UUID","https://github.com/tangency-labs/solidcraft/issues/36631#issuecomment-8036958473"],["Abweichende XML-Schlüssel für die Isttransformation","https://github.com/tangency-labs/scx/issues/436#issuecomment-8119587688"],["Virtueller Messstreifen nach Richtungswechsel","https://github.com/tangency-labs/fieldcraft/issues/1786#issuecomment-8119364613"],["Gleichteilkorrelation und doppelte Anzeige","https://github.com/tangency-labs/solidcraft/issues/36591#issuecomment-8030805213"],["Lokale Größenprüfung und Hüllenprüfung","https://github.com/tangency-labs/solidcraft/issues/36550#issuecomment-8031098140"],["Bezugsfolge je Vorkommen","https://github.com/tangency-labs/solidcraft/issues/36628#issuecomment-8119374020"],["Vertauschte Messpunkte","https://github.com/NeoTech/Camcraft/issues/7730#issuecomment-8116703340"]]
            links += '<details><summary>11 Beiträge</summary><ul>' + ''.join(
                f'<li><a href="{escape(url)}" target="_blank" rel="noopener">{escape(name)}</a></li>'
                for name, url in belege) + '</ul></details>'
        liste = []
        for k in keys:
            i = daten.get(k, {})
            status = ('behoben' if erledigt(i) else 'offen' if i.get('state') == 'OPEN'
                      else 'anderweitig geschlossen' if i.get('stateReason') else 'Stand fehlt')
            liste.append(f'<li>{link(k, i.get("title",""))} · {status}</li>')
        details = (f'<details><summary style="cursor:pointer">{len(keys)} anzeigen</summary>'
                   f'<ul style="padding-left:16px;min-width:16em">{"".join(liste)}</ul></details>') if keys else '0'
        zeilen.append(f'<tr><td><strong>{escape(thema)}</strong></td><td>{escape(inhalt)}</td>'
                      f'<td>{details}</td><td>{links}</td><td style="white-space:nowrap">{quote(keys,daten)}</td></tr>')
    if alle & sammler:
        raise ValueError('Sammelissue als Einzelissue gezählt')
    kategorien = []
    for p, name in [('FC','Fieldcraft'),('CA','Camcraft'),('PC','PCBcraft')]:
        url = 'https://github.com/' + REPOS[p] + '/issues'
        keys = sorted((k for k in daten if k[0] == p), reverse=True)
        offen = sum(daten[k]['state'] == 'OPEN' for k in keys)
        items = ''.join('<li>' + link(k,daten[k]['title']) + (' · offen' if daten[k]['state']=='OPEN' else ' · geschlossen') + '</li>' for k in keys)
        kategorien.append(f'<details class="sb-card"><summary style="cursor:pointer"><b>{name}</b> · {len(keys)} eigene Issues, {offen} offen</summary>'
                          f'<p><a href="{url}">Alle Upstream-Issues</a> · <a href="{url}?q=is%3Aissue+commenter%3Amaxwxyz+-author%3Amaxwxyz">Von maxwxyz kommentierte fremde Issues</a></p>'
                          + (f'<ul>{items}</ul>' if items else '') + '</details>')
    return f"""<section aria-labelledby="recherchen"><h2 id="recherchen">Abgeschlossene Recherchen</h2>
<p>{len(zeilen)} Themen · {len(alle)} zugeordnete Einzelissues · behoben {quote(alle,daten)}</p>
<p class="sb-mut">Abgeschlossene Untersuchungsstände. Vertiefungen erscheinen unter „Läuft gerade“. Die Zuordnung zu den Studien folgt den dokumentierten Issue-Reihen von maxwxyz. Jede Nummer zählt einmal. Sammelissues, PRs und reine Verweise zählen separat. Nur auf GitHub als erledigt geschlossene Issues zählen als behoben. Die Quote misst den Issue-Stand, keine Normabdeckung. Ein Strich bedeutet, dass kein Sammler oder keine Berechnungsgrundlage vorliegt.</p>
<div class="sb-card sb-scroll" tabindex="0" role="region" aria-label="Recherchethemen"><table><thead><tr>
<th>Thema</th><th>Inhalt</th><th>Erzeugte Issues</th><th>Sammelissue</th><th>Behoben</th>
</tr></thead><tbody>{''.join(zeilen)}</tbody></table></div></section>
<section aria-labelledby="fachrepos"><h2 id="fachrepos">Fieldcraft, Camcraft und PCBcraft</h2>
<p class="sb-mut">Eigene Issues einschließlich Sammelissues und Links zu den Diskussionen im jeweiligen Projekt.</p>
{''.join(kategorien)}</section>"""
