#!/usr/bin/env python3
"""Fills vorlage.html with public GitHub numbers.  seite.py TARGET.html"""
import collections, datetime, html, json, os, sys
ZIEL = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
ERLAUBT = {"themen": ("id", "thema", "issues", "fertig", "loest", "teil", "ohne", "prozent_fertig", "prozent_mit_pr", "prs", "prs_offen", "prs_entwurf", "prs_gelandet", "sammel"),
  "repos": ("repo", "issues", "mit_pr", "mein_pr", "ohne_pr", "prs_offen", "prs_ready", "prs_entwurf", "prs_gelandet", "prs_zurueck"), "stand": ("zeit",),
  "prliste": ("id", "nr", "repo", "titel", "status", "thema", "loest", "teil", "prs", "ci", "review", "konflikt", "labels", "erstellt", "push", "kommentar", "kommentar_von", "letzte"),
  "uireview": ("id", "nr", "art", "titel", "autor", "status", "ci", "review", "konflikt", "labels", "erstellt", "push", "kommentar", "kommentar_von", "letzte"),
  "eintraege": ("id", "art", "titel", "zustand", "t", "prs", "stufe")}
daten = {n: [{k: r[k] for k in F if k in r} for r in json.load(open(f"out/{n}.json"))["rows"]] for n, F in ERLAUBT.items()}
G = []
for key, L in json.load(open("prs.json")).items():
    for x in L:
        if x["gelandet"] or x["mergedAt"]: G.append(((x["mergedAt"] or x["closedAt"]), key.split("|")[0], x["number"], x["title"]))
G.sort(reverse=True)
ort = lambda z: datetime.datetime.fromisoformat(z.replace("Z", "+00:00")).astimezone()
heute = datetime.datetime.now().astimezone().date(); T = [heute - datetime.timedelta(days=i) for i in range(13, -1, -1)]
n = collections.Counter(ort(g[0]).date() for g in G); h = max([n[t] for t in T] + [1])
balken = "".join(f'<div class="zl-t" title="{t:%d.%m.}: {n[t]} gelandet"><b>{n[t] or ""}</b><i style="height:{round(84 * n[t] / h)}px"></i><span>{t:%d.%m.}</span></div>' for t in T)
liste = "".join(f'<li><span class="sb-mut">{ort(z):%d.%m. %H:%M}</span> <a href="https://github.com/{r}/pull/{k}" target="_blank" rel="noopener">{r.split("/")[1]} {k}</a> {html.escape(t)}</li>' for z, r, k, t in G[:12])
zuletzt = f'''<style>.zl{{display:grid;grid-template-columns:minmax(280px,2fr) 3fr;gap:var(--cds-gap-md)}}@media(max-width:900px){{.zl{{grid-template-columns:1fr}}}}.zl-b{{display:flex;align-items:flex-end;gap:4px;margin-top:var(--cds-gap-sm)}}.zl-t{{flex:1;text-align:center;font-size:11px;min-width:0}}.zl-t b{{display:block;font-weight:600}}.zl-t i{{display:block;background:var(--sb-hue);border-radius:4px 4px 0 0}}.zl-t span{{display:block;color:var(--color-fg-muted);border-top:1px solid var(--color-border-line);padding-top:3px;white-space:nowrap;overflow:hidden}}.zl-t:nth-child(even) span{{color:transparent}}.zl ul{{margin:0;padding:0;list-style:none;display:grid;gap:5px}}</style>
  <section><h2 id="zuletzt">Zuletzt gelandet</h2><div class="zl"><div class="sb-card"><p class="sb-mut">PRs je Tag, letzte 14 Tage, zusammen {sum(n[t] for t in T)}</p><div class="zl-b">{balken}</div></div><div class="sb-card"><ul>{liste}</ul></div></div></section>'''
js = json.dumps(daten, ensure_ascii=False).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
s = open("vorlage.html").read()
for a, b in (("<!--ZULETZT-->", zuletzt), ("/*DATEN*/", f"window.DATEN={js};")): assert s.count(a) == 1, a; s = s.replace(a, b)
open(ZIEL, "w").write(s); print("geschrieben:", len(s) // 1024, "KB, gelandet:", len(G))
