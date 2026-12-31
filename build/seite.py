#!/usr/bin/env python3
"""Fills vorlage.html with public GitHub numbers.  seite.py TARGET.html"""
import collections, datetime, html, json, os, sys
ZIEL = os.path.abspath(sys.argv[1]); os.chdir(os.path.dirname(os.path.abspath(__file__)))
ERLAUBT = {"themen": ("id", "thema", "issues", "fertig", "loest", "teil", "ohne", "prozent_fertig", "prozent_mit_pr", "prs", "prs_offen", "prs_entwurf", "prs_gelandet", "sammel"),
  "repos": ("repo", "issues", "mit_pr", "mein_pr", "ohne_pr", "prs_offen", "prs_ready", "prs_entwurf", "prs_gelandet", "prs_zurueck", "issues_gesamt", "mit_code", "mit_code_eigen") + tuple(
      "loc_"+g+suffix for g in ("merged","integriert","offen","geschlossen","alle") for suffix in ("","_plus","_minus")), "stand": ("zeit",),
  "prliste": ("id", "nr", "repo", "titel", "status", "thema", "loest", "teil", "prs", "ci", "review", "konflikt", "labels", "erstellt", "push", "kommentar", "kommentar_von", "letzte"),
  "uireview": ("id", "nr", "art", "titel", "autor", "status", "ci", "review", "konflikt", "labels", "erstellt", "push", "kommentar", "kommentar_von", "letzte"),
  "aufmerksam": ("id", "nr", "repo", "titel", "grund", "wartet", "schritt", "auch", "seit", "tage", "gefragt", "rang"),
  "eintraege": ("id", "art", "titel", "zustand", "t", "prs", "stufe")}
def zeilen(n):
    """Rows of a table. The hourly run on GitHub does not compute every table: it keeps the rows of the present page, without what has landed or closed since."""
    if os.path.exists(f"out/{n}.json"): return json.load(open(f"out/{n}.json"))["rows"]
    print(f"{n}: not computed here, rows of the present page kept")
    try: alt = json.JSONDecoder().raw_decode(open(ZIEL).read().split("window.DATEN=", 1)[1])[0].get(n, [])
    except (OSError, IndexError, ValueError): return []
    offen = {r["id"] for r in json.load(open("out/prliste.json"))["rows"] if r["status"] in ("Ready", "Entwurf")}; pr = {r["id"] for r in json.load(open("out/prliste.json"))["rows"]}
    return [r for r in alt if r.get("id") not in pr or r["id"] in offen]
daten = {n: [{k: r[k] for k in F if k in r} for r in zeilen(n)] for n, F in ERLAUBT.items()}
G = []
for key, L in json.load(open("prs.json")).items():
    for x in L:
        if x["gelandet"] or x["mergedAt"]: G.append(((x["mergedAt"] or x["closedAt"]), key.split("|")[0], x["number"], x["title"]))
G.sort(reverse=True)
ort = lambda z: datetime.datetime.fromisoformat(z.replace("Z", "+00:00")).astimezone()
heute = datetime.datetime.now().astimezone().date(); T = [heute - datetime.timedelta(days=i) for i in range(13, -1, -1)]
n = collections.Counter(ort(g[0]).date() for g in G); h = max([n[t] for t in T] + [1])
balken = "".join(f'<div class="zl-t" title="{t:%d.%m.}: {n[t]} gelandet"><b>{n[t] or ""}</b><i style="height:{round(84 * n[t] / h)}px"></i><span>{t:%d.%m.}</span></div>' for t in T)
K = {"SC": ("tangency-labs/solidcraft", ""), "SX": ("tangency-labs/scx", "scx "), "FC": ("tangency-labs/fieldcraft", "FieldCraft "), "CA": ("NeoTech/Camcraft", "Camcraft "), "PC": ("tangency-labs/pcbcraft", "PCBcraft "), "CM": ("cadmpeg/cadmpeg", "cadmpeg ")}
E = {r["id"]: r for r in daten["eintraege"]}; e = html.escape
def ln(s):
    A = [x.split(":") for x in (s or "").split()]; B = [f'<a href="https://github.com/{K[r][0]}/{"pull" if E.get(r + ":" + k, {}).get("art") == "PR" else "issues"}/{k}" data-gh="{r}:{k}" target="_blank" rel="noopener">{K[r][1]}{k}</a>' for r, k in A if r in K and k.isdigit()]
    return ", ".join(B[:4]) + (f' <details><summary>und {len(B) - 4} weitere</summary>{", ".join(B[4:])}</details>' if len(B) > 4 else "")
tab = lambda kopf, zeilen: '<div class="sb-card sb-scroll"><table><thead><tr>' + "".join(f"<th>{k}</th>" for k in kopf) + "</tr></thead><tbody>" + "".join("<tr>" + "".join(z) + "</tr>" for z in zeilen) + "</tbody></table></div>"
td = lambda x, c="": f'<td class="{c}">{x}</td>'
PL = {r["id"]: r for r in daten["prliste"]}; KURZ = {v[0]: k for k, v in K.items()}
def zeile(z, r, k, t):
    p = PL.get(f"{KURZ.get(r)}:{k}", {})
    return [td(f"{ort(z):%d.%m.%Y %H:%M}", "sb-nw"), td(e(r.split("/")[1]), "sb-nw"), td(f'<a href="https://github.com/{r}/pull/{k}" target="_blank" rel="noopener">{k}</a>', "sb-nw"), td(e(t), "sb-w"), td(e(p.get("thema", ""))), td(ln(" ".join(filter(None, (p.get("loest"), p.get("teil"))))), "sb-refs")]
zuletzt = f'''<style>.zl-b{{display:flex;align-items:flex-end;gap:4px;margin-top:var(--cds-gap-sm)}}.zl-t{{flex:1;text-align:center;font-size:11px;min-width:0}}.zl-t b{{display:block;font-weight:600}}.zl-t i{{display:block;background:var(--sb-hue);border-radius:4px 4px 0 0}}.zl-t span{{display:block;color:var(--color-fg-muted);border-top:1px solid var(--color-border-line);padding-top:3px;white-space:nowrap}}.zl-t:nth-child(even) span{{color:transparent}}#landed .sb-scroll{{max-height:520px;overflow:auto}}#landed tr[hidden]{{display:none}}</style>
  <section id="landed"><h2 id="zuletzt">Zuletzt gelandet</h2><div class="sb-card"><p class="sb-mut">PRs je Tag, letzte 14 Tage, zusammen {sum(n[t] for t in T)}</p><div class="zl-b">{balken}</div></div>
  <p><label>Suche <input type="search" id="landed-find" placeholder="Titel, Nummer, Thema oder Datum"></label> <output id="landed-total" aria-live="polite">{len(G)} PRs</output></p>{tab(["Gelandet", "Repo", "PR", "Titel", "Thema", "Issues"], [zeile(*g) for g in G])}</section>'''
if os.path.exists("plan.json"):
    P = json.load(open("plan.json")); O = collections.Counter(x["wer"] for x in P["laeuft"])
    def kont():
        Z = []; jetzt = datetime.datetime.now().strftime("%Y-%m-%d %H:%M"); de = lambda z: f"{z[8:10]}.{z[5:7]}., {z[11:]} Uhr"
        for a in P.get("kontingente", []):
            wo = td(e(a["agent"]), "sb-nw") + td(e(a.get("anbieter") or ""), "sb-nw")
            for f, k in a["fenster"].items():
                alt = k["reset"] < jetzt; Z.append([wo, td(e(f), "sb-nw"), td("neu begonnen, noch nicht gemeldet" if alt else balk(k["prozent"])), td("" if alt else f"{100 - k['prozent']} %", "sb-nw"), td(de(k["reset"]), "sb-nw"), td(de(k["stand"]), "sb-nw")])
            if not a["fenster"]: Z.append([wo, td(""), td("nicht gemeldet"), td(""), td(""), td("")])
        return tab(["Agent", "Anbieter", "Zeitraum", "Verbraucht", "Frei", "Beginnt neu", "Gemeldet"], Z)
    balk = lambda p: f'<span class="sb-prog"><i style="width:{max(0, min(100, int(p)))}%"></i></span>{int(p)} %'
    zuletzt = f'''  <section data-plan="{e(P['stand'])}"><h2 id="laeuft">Läuft gerade</h2><p class="sb-mut">{len(P["laeuft"])} Aufgaben, {", ".join(f"{n} bei {a}" for a, n in O.most_common())}. Aufgabenliste vom {P["stand"]} Uhr, Fortschritt geschätzt. Die Aufgabenliste prüft im sichtbaren Tab jede Minute auf neue Veröffentlichungen.</p>{tab(["Thema", "Aufgabe", "PR", "Issue", "Wer", "Wo", "Fortschritt"], [[td(e(x["thema"])), td(e(x["text"]), "sb-w"), td(ln(x["pr"]), "sb-refs"), td(ln(x["issue"]), "sb-refs"), td(e(x["wer"]), "sb-nw"), td(e(x["wo"]), "sb-nw"), td(balk(x["prozent"]), "sb-nw")] for x in P["laeuft"]])}</section>
  <section><h2 id="warteschlange">Warteschlange</h2>
  <p>Direkte Aufträge zuerst, danach in Themenreihenfolge. Laufende Aufgaben stehen oben.</p>
  <p><label>Suche <input type="search" id="queue-find" placeholder="Thema, Nummer oder Status"></label> <output id="queue-total" aria-live="polite">{len(P["warteschlange"])} Aufgaben</output></p>{tab(["Thema", "Aufgabe", "Issue oder PR", "Wartet auf", "Wer", "Wo geplant"], [[td(e(x["thema"])), td(e(x["text"]), "sb-w"), td(ln(x["pr"]), "sb-refs"), td(e(x["wartet"])), td(e(x["wer"]), "sb-nw"), td(e(x.get("wo","offen")), "sb-nw")] for x in P["warteschlange"]])}</section>
  <section><h2 id="kontingente">Kontingente</h2>{kont()}</section>
''' + zuletzt
from forschung import forschungsabschnitt
zuletzt += forschungsabschnitt()
js = json.dumps(daten, ensure_ascii=False).replace("</", "<\\/").replace("\u2028", "\\u2028").replace("\u2029", "\\u2029")
s = open("vorlage.html").read()
for a, b in (("<!--ZULETZT-->", zuletzt), ("/*DATEN*/", f"window.DATEN={js};")): assert s.count(a) == 1, a; s = s.replace(a, b)
s = s.replace("</body>", r'''<script id="refresh-plan">
(() => {
  function filterQueue(query) {
    const rows = document.getElementById("warteschlange")?.closest("section").querySelectorAll("tbody tr");
    if (!rows) return;
    let count = 0;
    for (const row of rows) {
      const match = Array.from(row.cells, cell => cell.textContent).join(" ").toLowerCase().includes(query.trim().toLowerCase().replace(/^#/, ""));
      row.hidden = !match;
      if (match) count++;
    }
    document.getElementById("queue-total").textContent = count + " von " + rows.length + " Aufgaben";
  }
  function filterLanded(query) {
    const rows = document.querySelectorAll("#landed tbody tr"), wanted = query.trim().toLowerCase().replace(/^#/, "");
    let count = 0;
    for (const row of rows) {
      row.hidden = !Array.from(row.cells, cell => cell.textContent).join(" ").toLowerCase().includes(wanted);
      if (!row.hidden) count++;
    }
    document.getElementById("landed-total").textContent = wanted ? count + " von " + rows.length + " PRs" : rows.length + " PRs";
  }
  document.addEventListener("input", e => {
    if (e.target.id === "landed-find") filterLanded(e.target.value);
    if (e.target.id === "queue-find") filterQueue(e.target.value);
  });
  if (location.protocol !== "https:" || !document.getElementById("laeuft")) return;
  const ids = ["laeuft", "warteschlange", "kontingente"];
  const section = (doc, id) => doc.getElementById(id)?.closest("section");
  const stamp = doc => section(doc, "laeuft")?.dataset.plan;
  const opts = {cache: "no-store", credentials: "omit", mode: "same-origin", redirect: "error"};
  let checking = false;
  async function checkPlan() {
    if (checking || document.hidden || !navigator.onLine) return;
    checking = true;
    try {
      const minute = Math.floor(Date.now() / 60000);
      const plan = await fetch("./build/plan.json?v=" + minute, opts);
      if (!plan.ok) return;
      const {stand} = await plan.json();
      const time = s => Date.parse((s || "").replace(/^(\d\d)\.(\d\d)\.(\d{4}), (\d\d:\d\d)$/, "$3-$2-$1T$4:00Z"));
      if (!(time(stand) > time(stamp(document)))) return;
      const page = await fetch("./index.html?v=" + minute, opts);
      if (!page.ok) return;
      const next = new DOMParser().parseFromString(await page.text(), "text/html");
      if (stamp(next) !== stand || document.hidden) return;
      const rows = ids.map(id => [section(document, id), section(next, id)]);
      if (rows.some(([a, b]) => !a || !b || a.contains(document.activeElement))) return;
      const query = document.getElementById("queue-find").value;
      const script = Array.from(next.scripts).find(s => s.textContent.startsWith("window.DATEN="));
      if (!script) return;
      const payload = JSON.parse(script.textContent.split("\n", 1)[0].slice("window.DATEN=".length, -1));
      Object.assign(window.DATEN, payload);
      for (const id of new Set(Array.from(document.querySelectorAll("[data-draw]"), n => n.dataset.draw))) dash.draw(id);
      for (const [a, b] of rows) a.replaceWith(b);
      document.getElementById("queue-find").value = query;
      filterQueue(query);
    } catch {
      // Keep the last complete view while offline or during deployment.
    } finally {
      checking = false;
    }
  }
  document.addEventListener("visibilitychange", checkPlan);
  window.addEventListener("online", checkPlan);
  setInterval(checkPlan, 60000);
  checkPlan();
})();
</script></body>''')
s = s.replace("</body>", f"<!-- page-time:{int(os.path.getmtime('out/stand.json'))} --></body>")   # age of the numbers
open(ZIEL, "w").write(s); print("geschrieben:", len(s) // 1024, "KB, gelandet:", len(G))
