"""Příprava na závěrečnou zkoušku – Studium pro ředitele škol (RS_23)."""
import datetime as dt
import hashlib
import html
import json
import random
import re
from pathlib import Path

import streamlit as st

try:
    from streamlit_js_eval import streamlit_js_eval
except ImportError:  # aplikace funguje i bez ukládání do prohlížeče
    streamlit_js_eval = None

st.set_page_config(page_title="Zkouška RS_23", page_icon="📚", layout="centered",
                   initial_sidebar_state="collapsed")

ZAKLAD = Path(__file__).parent
DATA = ZAKLAD / "data" if (ZAKLAD / "data" / "podklady.json").exists() else ZAKLAD
LS_KEY = "rs23_pokrok_v1"
DNES = dt.date.today()
VYCHOZI_KONEC = dt.date(2027, 4, 30)

BARVY = {"A": ("#DCEBFA", "#2F5D8A"), "B": ("#F8E1E7", "#9C3D57"), "C": ("#FBEBD3", "#94601A"),
         "D": ("#DDF1EA", "#2E7560"), "E": ("#E9E3F7", "#5B4697"), "F": ("#E3F0DC", "#47713A"),
         "G": ("#E9E7E3", "#5A5650")}

# ---------- vzhled ----------
st.markdown("""
<style>
:root {--hl: #3D8B83; --hl-tmava: #2F6F68; --hl-svetla: #E3F1EE; --pozadi: #FAF8F4; --text: #2B2D2F; --tlum: #8A8F94; --okraj: #E8E4DC;}
.stApp {background: var(--pozadi);}
header[data-testid="stHeader"] {background: transparent;}
.block-container {padding-top: 3.6rem; padding-bottom: 4rem; max-width: 760px;}
h1, h2, h3, h4 {color: var(--text); letter-spacing: -0.01em;}
.karta {background: #fff; border: 1px solid var(--okraj); border-radius: 18px;
        padding: 1.1rem 1.25rem; margin: 0.4rem 0 0.9rem 0; box-shadow: 0 2px 6px rgba(60,50,30,.04);}
.hero {background: linear-gradient(135deg, #E3F1EE 0%, #F4F1E8 100%);
       border: 1px solid #D4E7E2; border-radius: 22px; padding: 1.3rem 1.4rem; margin-bottom: 1rem;}
.hero .nad {font-size: .78rem; text-transform: uppercase; letter-spacing: .09em; color: var(--hl); font-weight: 700;}
.hero .tema {font-size: 1.35rem; font-weight: 700; line-height: 1.3; margin: .35rem 0 .3rem 0; color: var(--text);}
.stitek {display: inline-block; padding: .15rem .65rem; border-radius: 999px; font-size: .74rem;
         font-weight: 700; margin-right: .4rem;}
.cisla {display: flex; gap: .6rem; margin: .2rem 0 1rem 0; flex-wrap: wrap;}
.cislo {flex: 1 1 22%; min-width: 120px; background: #fff; border: 1px solid var(--okraj); border-radius: 16px;
        padding: .75rem .8rem; text-align: center;}
.cislo b {display: block; font-size: 1.45rem; color: var(--text);}
.cislo span {font-size: .75rem; color: var(--tlum);}
.kroky {display: flex; gap: .45rem; margin: .3rem 0 1rem 0;}
.krok {flex: 1; text-align: center; font-size: .82rem; padding: .5rem .2rem; border-radius: 12px;
       background: #EFEBE3; color: var(--tlum); font-weight: 600;}
.krok.aktivni {background: var(--hl); color: #fff;}
.krok.hotovy {background: var(--hl-svetla); color: var(--hl-tmava);}
.otazka-kviz {font-size: 1.12rem; font-weight: 650; line-height: 1.4; margin: .2rem 0 .8rem 0; color: var(--text);}
.odp {border-radius: 14px; padding: .7rem .95rem; margin: .35rem 0; border: 1px solid var(--okraj); background: #fff;}
.odp.ok {background: #E6F4EA; border-color: #A8D5B5;}
.odp.spatne {background: #FBEDEA; border-color: #EDB9AE;}
.vysvetleni {background: #fff; border-left: 4px solid var(--hl); border-radius: 10px; padding: .75rem .95rem;
             margin-top: .6rem; font-size: .93rem;}
.bod {background: #fff; border: 1px solid var(--okraj); border-radius: 14px; padding: .6rem .85rem; margin: .35rem 0;}
.skryty {background: repeating-linear-gradient(45deg,#F4F1EA,#F4F1EA 8px,#EFEBE3 8px,#EFEBE3 16px);
         color: transparent; border: 1px dashed #DDD6C9; border-radius: 14px; padding: .6rem .85rem; margin: .35rem 0;}
.tlumene {color: var(--tlum); font-size: .85rem;}
/* tlačítka */
div[data-testid="stButton"] button, div[data-testid="stFormSubmitButton"] button,
div[data-testid="stDownloadButton"] button {border-radius: 14px; min-height: 2.8rem;
        border: 1px solid var(--okraj); background: #fff; color: var(--text);}
div[data-testid="stButton"] button:hover, div[data-testid="stFormSubmitButton"] button:hover {
        border-color: var(--hl); color: var(--hl-tmava);}
button[kind="primary"], button[data-testid="stBaseButton-primary"], button[kind="primaryFormSubmit"] {
        background: var(--hl) !important; border-color: var(--hl) !important; color: #fff !important;}
button[kind="primary"]:hover, button[data-testid="stBaseButton-primary"]:hover {
        background: var(--hl-tmava) !important; border-color: var(--hl-tmava) !important;}
/* menu, průběh, záložky */
div[data-testid="stProgress"] div[role="progressbar"] > div > div {background-color: var(--hl) !important;}
button[data-testid="stBaseButton-segmented_controlActive"] {background: var(--hl-svetla) !important;
        color: var(--hl-tmava) !important; border-color: var(--hl) !important;}
.stTabs [aria-selected="true"] {color: var(--hl-tmava) !important;}
.stTabs [data-baseweb="tab-highlight"] {background-color: var(--hl) !important;}
div[data-testid="stExpander"] details {border-radius: 14px; background: #fff; border-color: var(--okraj);}
div[data-testid="stVerticalBlockBorderWrapper"] {background: #fff; border-radius: 16px;}
</style>
""", unsafe_allow_html=True)


# ---------- data ----------
@st.cache_data
def nacti_data():
    podklady = json.loads((DATA / "podklady.json").read_text(encoding="utf-8"))
    testy = json.loads((DATA / "testy.json").read_text(encoding="utf-8"))
    return podklady["otazky"], podklady["extra"], testy


def rozdel_odpoved(text):
    """Oddělí rámečky „ŘEČENO NA PŘEDNÁŠCE“ od vlastní odpovědi."""
    radky = text.split("\n")
    for i, r in enumerate(radky):
        if "ŘEČENO NA PŘEDNÁŠCE" in r:
            return "\n".join(radky[:i]).strip(), "\n".join(radky[i:]).strip()
    return text, ""


def body_shrnuti(text):
    return [r[2:].strip() for r in text.split("\n") if r.startswith("- ")]


OTAZKY, EXTRA, TESTY = nacti_data()
PORADI = [o["cislo"] for o in OTAZKY]
PODLE_CISLA = {o["cislo"]: o for o in OTAZKY}
TESTY_PODLE_TEMATU = {}
for _i, _t in enumerate(TESTY):
    TESTY_PODLE_TEMATU.setdefault(_t["tema"], []).append(_i)


def pismeno_bloku(c):
    m = re.match(r"Blok ([A-G])", PODLE_CISLA[c]["blok"])
    return m.group(1) if m else "A"


def stitek(c):
    p = pismeno_bloku(c)
    nazev_bloku = PODLE_CISLA[c]["blok"].split("–", 1)[-1].strip()
    return (f"<span class='stitek' style='background:{BARVY[p][0]};color:{BARVY[p][1]}'>Blok {p}</span>"
            f"<span class='tlumene'>{html.escape(nazev_bloku)}</span>")


def nazev(c, kratky=False):
    n = PODLE_CISLA[c]["nazev"]
    if kratky and len(n) > 70:
        n = n[:67] + "…"
    return f"{c}. {n}"


# ---------- pokrok (localStorage) ----------
def prazdny_pokrok():
    return {"start": DNES.isoformat(), "konec": VYCHOZI_KONEC.isoformat(),
            "nastudovano": {}, "vysledky": [], "chyby": {}, "karty": {}, "aktivita": []}


def nacti_pokrok():
    if "pokrok" in st.session_state:
        return
    if streamlit_js_eval is None:
        st.session_state.pokrok = prazdny_pokrok()
        return
    raw = streamlit_js_eval(js_expressions=f"localStorage.getItem('{LS_KEY}') || '{{}}'",
                            key="nacteni_pokroku")
    if raw is None:
        st.info("Načítám uložený pokrok…")
        if st.button("Pokračovat bez uloženého pokroku"):
            st.session_state.pokrok = prazdny_pokrok()
            st.rerun()
        st.stop()
    try:
        data = json.loads(raw) if raw else {}
    except (json.JSONDecodeError, TypeError):
        data = {}
    pokrok = prazdny_pokrok()
    pokrok.update({k: v for k, v in data.items() if k in pokrok})
    st.session_state.pokrok = pokrok


def uloz_pokrok():
    if streamlit_js_eval is None:
        return
    text = json.dumps(st.session_state.pokrok, ensure_ascii=False)
    h = hashlib.md5(text.encode()).hexdigest()[:12]
    streamlit_js_eval(js_expressions=f"localStorage.setItem('{LS_KEY}', {json.dumps(text)}); 1",
                      key=f"ulozeni_{h}")


nacti_pokrok()
P = st.session_state.pokrok


def zaznamenej_aktivitu():
    d = DNES.isoformat()
    if d not in P["aktivita"]:
        P["aktivita"].append(d)


def serie():
    dny = set(P["aktivita"])
    n, d = 0, DNES
    if d.isoformat() not in dny:
        d -= dt.timedelta(days=1)
    while d.isoformat() in dny:
        n += 1
        d -= dt.timedelta(days=1)
    return n


def uspesnost():
    posl = P["vysledky"][-10:]
    if not posl:
        return None
    return round(100 * sum(r["ok"] for r in posl) / max(sum(r["n"] for r in posl), 1))


# ---------- plán ----------
def plan():
    start = dt.date.fromisoformat(P["start"])
    konec = dt.date.fromisoformat(P["konec"])
    dnu = max((konec - start).days + 1, 1)
    n = len(PORADI)
    return {c: start + dt.timedelta(days=(i * dnu) // n) for i, c in enumerate(PORADI)}


def nastudovano(c):
    return str(c) in P["nastudovano"]


def oznac_nastudovano(c):
    P["nastudovano"][str(c)] = DNES.isoformat()
    zaznamenej_aktivitu()


# ---------- kvíz (otázky po jedné, hned zpětná vazba) ----------
def novy_kviz(typ, indexy, pocet, vahy_chyb=False):
    indexy = list(dict.fromkeys(indexy))
    if not indexy:
        return
    if vahy_chyb:  # častěji otázky, ve kterých se chybovalo
        pool = []
        for i in indexy:
            pool += [i] * (1 + 2 * P["chyby"].get(str(i), 0))
        vyber = []
        random.shuffle(pool)
        for i in pool:
            if i not in vyber:
                vyber.append(i)
            if len(vyber) >= pocet:
                break
    else:
        vyber = random.sample(indexy, min(pocet, len(indexy)))
    polozky = []
    for i in vyber:
        poradi = list(range(len(TESTY[i]["moznosti"])))
        random.shuffle(poradi)
        polozky.append({"i": i, "poradi": poradi, "odp": None})
    st.session_state.kviz = {"id": random.randint(0, 10**9), "typ": typ,
                             "polozky": polozky, "k": 0, "zapsano": False}


def odpovez(pol, j):
    pol["odp"] = j
    klic = str(pol["i"])
    if j == 0:
        if klic in P["chyby"]:
            P["chyby"][klic] -= 1
            if P["chyby"][klic] <= 0:
                del P["chyby"][klic]
    else:
        P["chyby"][klic] = P["chyby"].get(klic, 0) + 1
    zaznamenej_aktivitu()


def zobraz_kviz():
    kv = st.session_state.get("kviz")
    if not kv:
        return False
    pol_vse = kv["polozky"]
    n = len(pol_vse)
    k = kv["k"]
    hlavicka = st.columns([4, 1])
    hlavicka[0].markdown(f"**{kv['typ']}**")
    if hlavicka[1].button("✕", key=f"zavrit_{kv['id']}", help="Ukončit"):
        del st.session_state.kviz
        st.rerun()

    if k >= n:  # výsledek
        ok = sum(1 for p in pol_vse if p["odp"] == 0)
        if not kv["zapsano"]:
            P["vysledky"].append({"d": DNES.isoformat(), "typ": kv["typ"], "ok": ok, "n": n})
            kv["zapsano"] = True
        pct = round(100 * ok / max(n, 1))
        emoji = "🎉" if pct >= 80 else ("👍" if pct >= 60 else "💪")
        st.markdown(f"<div class='hero' style='text-align:center'><div class='nad'>Hotovo</div>"
                    f"<div class='tema'>{emoji} {ok} z {n} správně ({pct} %)</div></div>",
                    unsafe_allow_html=True)
        spatne = [p["i"] for p in pol_vse if p["odp"] != 0]
        c1, c2 = st.columns(2)
        if spatne and c1.button("🔁 Zopakovat chybné", use_container_width=True, type="primary"):
            novy_kviz("Opakování chybných", spatne, len(spatne))
            st.rerun()
        if c2.button("Hotovo", use_container_width=True):
            del st.session_state.kviz
            st.rerun()
        return True

    pol = pol_vse[k]
    q = TESTY[pol["i"]]
    st.progress(k / n, text=f"Otázka {k + 1} z {n}")
    st.markdown(f"<div class='tlumene'>Téma {html.escape(nazev(q['tema'], True))}</div>"
                f"<div class='otazka-kviz'>{html.escape(q['otazka'])}</div>", unsafe_allow_html=True)
    if pol["odp"] is None:
        for j in pol["poradi"]:
            if st.button(q["moznosti"][j], key=f"o_{kv['id']}_{k}_{j}", use_container_width=True):
                odpovez(pol, j)
                st.rerun()
    else:
        for j in pol["poradi"]:
            trida = "ok" if j == 0 else ("spatne" if j == pol["odp"] else "")
            znak = "✅ " if j == 0 else ("❌ " if j == pol["odp"] else "")
            st.markdown(f"<div class='odp {trida}'>{znak}{html.escape(q['moznosti'][j])}</div>",
                        unsafe_allow_html=True)
        st.markdown(f"<div class='vysvetleni'>💡 {html.escape(q['vysvetleni'])}</div>", unsafe_allow_html=True)
        st.write("")
        if st.button("Další otázka →" if k + 1 < n else "Zobrazit výsledek", type="primary",
                     use_container_width=True, key=f"dalsi_{kv['id']}_{k}"):
            kv["k"] += 1
            st.rerun()
    return True


# ---------- kartička (aktivní vybavování osnovy) ----------
def karticka(c, klic, po_hodnoceni=None):
    """Ukáže otázku a body osnovy postupně. Vrací True, pokud uživatelka ohodnotila."""
    body = body_shrnuti(PODLE_CISLA[c]["shrnuti"])
    stav_klic = f"odhaleno_{klic}_{c}"
    odhaleno = st.session_state.get(stav_klic, 0)
    st.markdown(f"<div class='karta'>{stitek(c)}<div class='otazka-kviz' style='margin-top:.5rem'>"
                f"{html.escape(nazev(c))}</div><div class='tlumene'>Zkuste si nejdřív sama říct osnovu "
                f"(4–6 bodů). Pak odkrývejte body a porovnejte.</div></div>", unsafe_allow_html=True)
    for i, b in enumerate(body):
        if i < odhaleno:
            st.markdown(f"<div class='bod'>{i + 1}. {html.escape(b)}</div>", unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='skryty'>{i + 1}. {html.escape(b)}</div>", unsafe_allow_html=True)
    if odhaleno < len(body):
        c1, c2 = st.columns(2)
        if c1.button("Odkrýt další bod", key=f"dalsi_bod_{klic}_{c}", type="primary", use_container_width=True):
            st.session_state[stav_klic] = odhaleno + 1
            st.rerun()
        if c2.button("Odkrýt vše", key=f"vse_{klic}_{c}", use_container_width=True):
            st.session_state[stav_klic] = len(body)
            st.rerun()
        return False
    st.markdown("**Jak vám to šlo?**")
    c1, c2, c3 = st.columns(3)
    hodnoceni = None
    if c1.button("😊 Uměla", key=f"h3_{klic}_{c}", use_container_width=True):
        hodnoceni = 3
    if c2.button("😐 Částečně", key=f"h2_{klic}_{c}", use_container_width=True):
        hodnoceni = 2
    if c3.button("😟 Neuměla", key=f"h1_{klic}_{c}", use_container_width=True):
        hodnoceni = 1
    if hodnoceni:
        P["karty"][str(c)] = {"h": hodnoceni, "d": DNES.isoformat()}
        zaznamenej_aktivitu()
        st.session_state.pop(stav_klic, None)
        if po_hodnoceni:
            po_hodnoceni()
        st.rerun()
    return False


def balicek_karet():
    """Nastudovaná témata seřazená: nejhůř hodnocená a nejdéle neopakovaná první."""
    nast = [int(c) for c in P["nastudovano"]]

    def klic(c):
        k = P["karty"].get(str(c))
        if not k:
            return (0, "")
        return (k["h"], k["d"])
    return sorted(nast, key=klic)


# ---------- stránky ----------
def stranka_dnes():
    if zobraz_kviz():
        return
    pl = plan()
    hotovo = len(P["nastudovano"])
    zbyva = max((dt.date.fromisoformat(P["konec"]) - DNES).days, 0)
    usp = uspesnost()
    st.markdown("## Ahoj 👋")
    st.markdown(f"""<div class='cisla'>
      <div class='cislo'><b>{hotovo}/{len(PORADI)}</b><span>nastudováno</span></div>
      <div class='cislo'><b>🔥 {serie()}</b><span>dní v řadě</span></div>
      <div class='cislo'><b>{usp if usp is not None else '–'}{' %' if usp is not None else ''}</b><span>úspěšnost testů</span></div>
      <div class='cislo'><b>{zbyva}</b><span>dní do konce plánu</span></div>
    </div>""", unsafe_allow_html=True)
    st.progress(hotovo / len(PORADI))

    cekajici = [c for c in PORADI if pl[c] <= DNES and not nastudovano(c)]
    navic = st.session_state.get("dnes_navic")
    if not cekajici and navic and not nastudovano(navic):
        cekajici = [navic]

    if cekajici:
        c = cekajici[0]
        stav = st.session_state.setdefault("krok", {})
        krok = stav.get(c, 1)
        st.markdown(f"<div class='hero'><div class='nad'>Dnešní téma"
                    f"{' · čekají ještě ' + str(len(cekajici) - 1) if len(cekajici) > 1 else ''}</div>"
                    f"<div class='tema'>{html.escape(nazev(c))}</div>{stitek(c)}</div>", unsafe_allow_html=True)
        tridy = ["hotovy" if i < krok else ("aktivni" if i == krok else "") for i in (1, 2, 3)]
        st.markdown(f"<div class='kroky'><div class='krok {tridy[0]}'>1 · Přečíst</div>"
                    f"<div class='krok {tridy[1]}'>2 · Vybavit si</div>"
                    f"<div class='krok {tridy[2]}'>3 · Ověřit</div></div>", unsafe_allow_html=True)
        o = PODLE_CISLA[c]
        if krok == 1:
            st.markdown("#### Shrnutí")
            st.markdown(o["shrnuti"])
            odpoved, prednasky = rozdel_odpoved(o["plny"])
            with st.expander("📄 Celá odpověď"):
                st.markdown(odpoved)
            if prednasky:
                with st.expander("🎤 Co zaznělo na přednáškách"):
                    st.markdown(prednasky)
            if st.button("Přečteno, jdu si to vybavit →", type="primary", use_container_width=True):
                stav[c] = 2
                st.rerun()
        elif krok == 2:
            def dalsi():
                stav[c] = 3
            karticka(c, "dnes", po_hodnoceni=dalsi)
            if st.button("← Zpět ke čtení"):
                stav[c] = 1
                st.rerun()
        else:
            st.markdown("Krátký test z tohoto tématu – odpovídáte po jedné otázce a hned vidíte vysvětlení.")
            c1, c2 = st.columns(2)
            if TESTY_PODLE_TEMATU.get(c) and c1.button("📝 Spustit test", type="primary", use_container_width=True):
                novy_kviz(f"Test: {nazev(c, True)}", TESTY_PODLE_TEMATU[c], 10)
                st.rerun()
            if c2.button("✅ Hotovo, mám nastudováno", use_container_width=True):
                oznac_nastudovano(c)
                stav.pop(c, None)
                st.session_state.pop("dnes_navic", None)
                st.toast("Téma označeno jako nastudované 🎉")
                st.rerun()
            if st.button("← Zpět"):
                stav[c] = 2
                st.rerun()
    else:
        dalsi = next((c for c in PORADI if not nastudovano(c)), None)
        if dalsi is None:
            st.balloons()
            st.markdown("<div class='hero'><div class='nad'>Gratuluji</div><div class='tema'>"
                        "Všech 51 otázek je nastudováno. Teď opakujte a simulujte zkoušku.</div></div>",
                        unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='hero'><div class='nad'>Na dnešek splněno ✨</div>"
                        f"<div class='tema'>Další téma podle plánu: {html.escape(nazev(dalsi))}</div>"
                        f"<span class='tlumene'>Na řadě {pl[dalsi].strftime('%d. %m.')}</span></div>",
                        unsafe_allow_html=True)
            if st.button("Chci ho už dnes →", type="primary"):
                st.session_state.dnes_navic = dalsi
                st.rerun()

    if P["nastudovano"]:
        st.markdown("#### 🔁 Rychlé opakování")
        c1, c2 = st.columns(2)
        if c1.button("5 otázek z nastudovaného", use_container_width=True):
            idx = [i for c in balicek_karet() for i in TESTY_PODLE_TEMATU.get(c, [])]
            novy_kviz("Rychlé opakování", idx, 5, vahy_chyb=True)
            st.rerun()
        if c2.button("Kartička na osnovu", use_container_width=True):
            st.session_state.prejit = "🃏 Kartičky"
            st.rerun()


def stranka_karty():
    balicek = balicek_karet()
    st.markdown("## 🃏 Kartičky")
    if not balicek:
        st.info("Kartičky jsou z nastudovaných témat. Označte první téma jako nastudované "
                "(na stránce Dnes nebo Čtení) a můžete začít.")
        return
    st.caption("Nejdřív ta, která vám šla nejhůř nebo jste je dlouho neopakovala.")
    c = balicek[0]
    k = P["karty"].get(str(c))
    if k:
        st.caption(f"Naposledy {k['d']} – {['', 'neuměla', 'částečně', 'uměla'][k['h']]}")
    karticka(c, "balicek")


def stranka_cteni():
    if zobraz_kviz():
        return
    st.markdown("## 📖 Čtení")
    hledat = st.text_input("Hledat", placeholder="🔍 např. výpovědní doba, školská rada…",
                           label_visibility="collapsed")
    if hledat:
        h = hledat.lower()
        moznosti = [c for c in PORADI if h in PODLE_CISLA[c]["plny"].lower() or h in PODLE_CISLA[c]["nazev"].lower()]
        st.caption(f"Nalezeno v {len(moznosti)} otázkách")
    else:
        moznosti = PORADI
    if not moznosti:
        return
    vybrana = st.session_state.get("cteni_vyber")
    if vybrana not in moznosti:
        vybrana = None

    if vybrana is None:
        bloky = []
        for c in moznosti:
            if PODLE_CISLA[c]["blok"] not in bloky:
                bloky.append(PODLE_CISLA[c]["blok"])
        for b in bloky:
            cisla = [c for c in moznosti if PODLE_CISLA[c]["blok"] == b]
            hot = sum(1 for c in cisla if nastudovano(c))
            p = pismeno_bloku(cisla[0])
            with st.expander(f"Blok {p} · {b.split('–', 1)[-1].strip()}  ({hot}/{len(cisla)})",
                             expanded=bool(hledat)):
                for c in cisla:
                    znak = "✅ " if nastudovano(c) else ""
                    if st.button(f"{znak}{nazev(c, True)}", key=f"vyber_{c}", use_container_width=True):
                        st.session_state.cteni_vyber = c
                        st.rerun()
        return

    c = vybrana
    o = PODLE_CISLA[c]
    if st.button("← Seznam otázek"):
        st.session_state.cteni_vyber = None
        st.rerun()
    st.markdown(f"<div class='hero'>{stitek(c)}<div class='tema'>{html.escape(nazev(c))}</div></div>",
                unsafe_allow_html=True)
    odpoved, prednasky = rozdel_odpoved(o["plny"])
    zalozky = ["Shrnutí", "Celá odpověď"] + (["🎤 Přednášky"] if prednasky else [])
    tabs = st.tabs(zalozky)
    with tabs[0]:
        st.markdown(o["shrnuti"])
    with tabs[1]:
        st.markdown(odpoved)
    if prednasky:
        with tabs[2]:
            st.markdown(prednasky)
    st.divider()
    c1, c2 = st.columns(2)
    if not nastudovano(c):
        if c1.button("✅ Nastudováno", use_container_width=True, type="primary"):
            oznac_nastudovano(c)
            st.toast("Uloženo 🎉")
            st.rerun()
    else:
        c1.caption(f"✅ Nastudováno {P['nastudovano'][str(c)]}")
    if TESTY_PODLE_TEMATU.get(c) and c2.button("📝 Test z tématu", use_container_width=True):
        novy_kviz(f"Test: {nazev(c, True)}", TESTY_PODLE_TEMATU[c], 10)
        st.rerun()
    i = PORADI.index(c)
    c3, c4 = st.columns(2)
    if i > 0 and c3.button(f"← {PORADI[i - 1]}.", use_container_width=True):
        st.session_state.cteni_vyber = PORADI[i - 1]
        st.rerun()
    if i + 1 < len(PORADI) and c4.button(f"{PORADI[i + 1]}. →", use_container_width=True):
        st.session_state.cteni_vyber = PORADI[i + 1]
        st.rerun()


def stranka_testy():
    if zobraz_kviz():
        return
    st.markdown("## 📝 Testy")
    nast = [int(k) for k in P["nastudovano"]]
    z_nast = [i for c in nast for i in TESTY_PODLE_TEMATU.get(c, [])]
    chyby = [int(k) for k in P["chyby"]]
    st.caption("Otázky jdou po jedné, u každé hned uvidíte správnou odpověď a vysvětlení.")

    def dlazdice(titulek, popis, klic, aktivni=True):
        with st.container(border=True):
            st.markdown(f"**{titulek}**  \n<span class='tlumene'>{popis}</span>", unsafe_allow_html=True)
            return st.button("Začít", key=klic, disabled=not aktivni, use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        if dlazdice("📚 Z nastudovaného", f"10 otázek · v bance {len(z_nast)}", "t_nast", bool(z_nast)):
            novy_kviz("Test z nastudovaného", z_nast, 10, vahy_chyb=True)
            st.rerun()
    with c2:
        if dlazdice("🎯 Celkový test", f"20 otázek ze všech {len(TESTY)}", "t_vse"):
            novy_kviz("Celkový test", list(range(len(TESTY))), 20)
            st.rerun()
    c3, c4 = st.columns(2)
    with c3:
        if dlazdice("🔁 Moje chyby", f"{len(chyby)} otázek, ve kterých jste chybovala", "t_chyby", bool(chyby)):
            novy_kviz("Opakování chyb", chyby, 10)
            st.rerun()
    with c4:
        with st.container(border=True):
            st.markdown("**🧩 Podle bloku**  \n<span class='tlumene'>15 otázek</span>", unsafe_allow_html=True)
            bloky = list(dict.fromkeys(o["blok"] for o in OTAZKY))
            blok = st.selectbox("Blok", bloky, label_visibility="collapsed",
                                format_func=lambda b: b.split("–")[0].strip() + " – " + b.split("–", 1)[-1].strip()[:28])
            if st.button("Začít", key="t_blok", use_container_width=True):
                idx = [i for c in PORADI if PODLE_CISLA[c]["blok"] == blok for i in TESTY_PODLE_TEMATU.get(c, [])]
                novy_kviz(f"Test – {blok.split('–')[0].strip()}", idx, 15)
                st.rerun()
    if not z_nast:
        st.caption("Test z nastudovaného se zpřístupní po označení prvního tématu jako nastudovaného.")


def stranka_zkouska():
    st.markdown("## 🎓 Zkouška")
    st.markdown("<div class='karta'><b>🎲 Simulace</b><br><span class='tlumene'>Vylosujte si otázku jako u "
                "zkoušky. 15 minut na osnovu na papír, pak 10 minut mluvte nahlas (klidně do kamery).</span></div>",
                unsafe_allow_html=True)
    jen_nast = st.toggle("Losovat jen z nastudovaných", value=bool(P["nastudovano"]))
    if st.button("Vylosovat otázku", type="primary", use_container_width=True):
        pool = [int(c) for c in P["nastudovano"]] if jen_nast and P["nastudovano"] else PORADI
        st.session_state.los = random.choice(pool)
        zaznamenej_aktivitu()
    if st.session_state.get("los"):
        c = st.session_state.los
        st.markdown(f"<div class='hero'>{stitek(c)}<div class='tema'>{html.escape(nazev(c))}</div></div>",
                    unsafe_allow_html=True)
        st.caption("Schéma odpovědi: předpis → kdo rozhoduje → co z toho plyne pro ředitele → příklad z vaší školy.")
        with st.expander("Ukázat shrnutí (až po přípravě!)"):
            st.markdown(PODLE_CISLA[c]["shrnuti"])
    st.divider()
    for e in EXTRA:
        with st.expander(e["nazev"]):
            st.markdown(e["text"])


def stranka_pokrok():
    st.markdown("## 📊 Pokrok")
    pl = plan()
    hotovo = len(P["nastudovano"])
    usp = uspesnost()
    c1, c2, c3 = st.columns(3)
    c1.metric("Nastudováno", f"{hotovo}/{len(PORADI)}")
    c2.metric("Série", f"{serie()} dní")
    c3.metric("Úspěšnost (10 testů)", f"{usp} %" if usp is not None else "–")
    if P["vysledky"]:
        st.line_chart([round(100 * r["ok"] / max(r["n"], 1)) for r in P["vysledky"]], height=170)

    st.markdown("#### Bloky")
    for b in dict.fromkeys(o["blok"] for o in OTAZKY):
        cisla = [c for c in PORADI if PODLE_CISLA[c]["blok"] == b]
        hot = sum(1 for c in cisla if nastudovano(c))
        st.progress(hot / len(cisla), text=f"{b}  ·  {hot}/{len(cisla)}")

    st.markdown("#### Plán")
    with st.form("plan"):
        c1, c2 = st.columns(2)
        start = c1.date_input("Začátek", dt.date.fromisoformat(P["start"]), format="DD.MM.YYYY")
        konec = c2.date_input("Vše nastudovat do", dt.date.fromisoformat(P["konec"]), format="DD.MM.YYYY")
        dnu = (konec - start).days + 1
        if st.form_submit_button("Uložit plán"):
            if konec <= start:
                st.error("Konec musí být po začátku.")
            else:
                P["start"], P["konec"] = start.isoformat(), konec.isoformat()
                st.rerun()
    if dnu > 0:
        st.caption(f"To je zhruba jedno téma každých {dnu / len(PORADI):.1f} dne. "
                   "Chcete-li jedno téma denně, nastavte konec 51 dní od začátku.")
    with st.expander("Rozpis plánu"):
        radky = []
        for c in PORADI:
            stav = "✅" if nastudovano(c) else ("⏰" if pl[c] < DNES else "")
            radky.append({"": stav, "Den": pl[c].strftime("%d. %m."), "Otázka": nazev(c, True)})
        st.dataframe(radky, hide_index=True, use_container_width=True)

    st.markdown("#### Záloha")
    st.caption("Pokrok se ukládá v tomto prohlížeči. Do jiného zařízení ho přenesete zálohou.")
    st.download_button("⬇️ Stáhnout zálohu", json.dumps(P, ensure_ascii=False, indent=1),
                       file_name=f"pokrok_rs23_{DNES.isoformat()}.json", mime="application/json")
    soubor = st.file_uploader("Nahrát zálohu", type="json")
    if soubor is not None and st.button("Obnovit ze zálohy"):
        try:
            data = json.loads(soubor.read().decode("utf-8"))
            novy = prazdny_pokrok()
            novy.update({k: v for k, v in data.items() if k in novy})
            st.session_state.pokrok = novy
            st.rerun()
        except Exception:  # noqa: BLE001
            st.error("Soubor se nepodařilo načíst.")
    with st.expander("Vymazat celý pokrok"):
        if st.button("Opravdu vymazat"):
            st.session_state.pokrok = prazdny_pokrok()
            st.rerun()


# ---------- navigace ----------
STRANKY = {"🏠 Dnes": stranka_dnes, "📖 Čtení": stranka_cteni, "📝 Testy": stranka_testy,
           "🃏 Kartičky": stranka_karty, "🎓 Zkouška": stranka_zkouska, "📊 Pokrok": stranka_pokrok}
if "prejit" in st.session_state:
    st.session_state.stranka = st.session_state.pop("prejit")
if st.session_state.get("stranka") not in STRANKY:
    st.session_state.stranka = "🏠 Dnes"
volba = st.segmented_control("Menu", list(STRANKY), key="stranka", label_visibility="collapsed")
if volba is None:  # odkliknutí aktivní položky
    volba = "🏠 Dnes"
STRANKY[volba]()
uloz_pokrok()
