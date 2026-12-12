"""Příprava na závěrečnou zkoušku – Studium pro ředitele škol (RS_23)."""
import datetime as dt
import hashlib
import json
import random
from pathlib import Path

import streamlit as st

try:
    from streamlit_js_eval import streamlit_js_eval
except ImportError:  # aplikace funguje i bez ukládání do prohlížeče
    streamlit_js_eval = None

st.set_page_config(page_title="Zkouška RS_23", page_icon="📚", layout="centered")

DATA = Path(__file__).parent / "data"
LS_KEY = "rs23_pokrok_v1"
DNES = dt.date.today()
VYCHOZI_KONEC = dt.date(2027, 4, 30)


# ---------- data ----------
@st.cache_data
def nacti_data():
    podklady = json.loads((DATA / "podklady.json").read_text(encoding="utf-8"))
    testy = json.loads((DATA / "testy.json").read_text(encoding="utf-8"))
    return podklady["otazky"], podklady["extra"], testy


OTAZKY, EXTRA, TESTY = nacti_data()
PORADI = [o["cislo"] for o in OTAZKY]          # pořadí podle bloků A–G
PODLE_CISLA = {o["cislo"]: o for o in OTAZKY}
TESTY_PODLE_TEMATU = {}
for i, t in enumerate(TESTY):
    TESTY_PODLE_TEMATU.setdefault(t["tema"], []).append(i)


def nazev(cislo, kratky=False):
    o = PODLE_CISLA[cislo]
    n = o["nazev"]
    if kratky and len(n) > 70:
        n = n[:67] + "…"
    return f"{cislo}. {n}"


# ---------- pokrok (localStorage) ----------
def prazdny_pokrok():
    return {"start": DNES.isoformat(), "konec": VYCHOZI_KONEC.isoformat(),
            "nastudovano": {}, "vysledky": [], "chyby": {}}


def nacti_pokrok():
    if "pokrok" in st.session_state:
        return
    if streamlit_js_eval is None:
        st.session_state.pokrok = prazdny_pokrok()
        return
    raw = streamlit_js_eval(js_expressions=f"localStorage.getItem('{LS_KEY}') || '{{}}'",
                            key="nacteni_pokroku")
    if raw is None:  # komponenta se ještě nenačetla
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


# ---------- plán ----------
def plan():
    """Každému tématu přiřadí den, kdy se má nastudovat."""
    start = dt.date.fromisoformat(P["start"])
    konec = dt.date.fromisoformat(P["konec"])
    dnu = max((konec - start).days + 1, 1)
    n = len(PORADI)
    return {c: start + dt.timedelta(days=(i * dnu) // n) for i, c in enumerate(PORADI)}


def nastudovano(c):
    return str(c) in P["nastudovano"]


def oznac_nastudovano(c):
    P["nastudovano"][str(c)] = DNES.isoformat()


# ---------- testy ----------
def novy_test(typ, indexy, pocet):
    vyber = random.sample(indexy, min(pocet, len(indexy)))
    polozky = []
    for i in vyber:
        poradi = list(range(len(TESTY[i]["moznosti"])))
        random.shuffle(poradi)
        polozky.append({"i": i, "poradi": poradi})
    st.session_state.test = {"id": random.randint(0, 10**9), "typ": typ,
                             "polozky": polozky, "hotovo": False, "odpovedi": {}}


def zobraz_test():
    t = st.session_state.get("test")
    if not t:
        return
    st.subheader(t["typ"])
    if not t["hotovo"]:
        with st.form(f"form_{t['id']}"):
            for k, pol in enumerate(t["polozky"]):
                q = TESTY[pol["i"]]
                st.markdown(f"**{k + 1}. {q['otazka']}**  \n"
                            f"<span style='color:gray;font-size:0.85em'>Téma {nazev(q['tema'], True)}</span>",
                            unsafe_allow_html=True)
                st.radio("Odpověď", [q["moznosti"][j] for j in pol["poradi"]], index=None,
                         key=f"q_{t['id']}_{k}", label_visibility="collapsed")
            odeslano = st.form_submit_button("Vyhodnotit", type="primary")
        if odeslano:
            spravne = 0
            for k, pol in enumerate(t["polozky"]):
                q = TESTY[pol["i"]]
                odp = st.session_state.get(f"q_{t['id']}_{k}")
                t["odpovedi"][k] = odp
                klic = str(pol["i"])
                if odp == q["moznosti"][0]:
                    spravne += 1
                    if klic in P["chyby"]:
                        P["chyby"][klic] = max(P["chyby"][klic] - 1, 0)
                        if P["chyby"][klic] == 0:
                            del P["chyby"][klic]
                else:
                    P["chyby"][klic] = P["chyby"].get(klic, 0) + 1
            P["vysledky"].append({"d": DNES.isoformat(), "typ": t["typ"],
                                  "ok": spravne, "n": len(t["polozky"])})
            t["hotovo"] = True
            st.rerun()
    else:
        posledni = P["vysledky"][-1] if P["vysledky"] else None
        if posledni:
            pct = round(100 * posledni["ok"] / max(posledni["n"], 1))
            st.success(f"Výsledek: {posledni['ok']} z {posledni['n']} ({pct} %)")
        for k, pol in enumerate(t["polozky"]):
            q = TESTY[pol["i"]]
            odp = t["odpovedi"].get(k)
            ok = odp == q["moznosti"][0]
            ikona = "✅" if ok else "❌"
            st.markdown(f"{ikona} **{k + 1}. {q['otazka']}**")
            if not ok:
                st.markdown(f"Vaše odpověď: {odp or '(bez odpovědi)'}  \nSprávně: **{q['moznosti'][0]}**")
            st.caption(f"{q['vysvetleni']} (téma {q['tema']})")
        if st.button("Zavřít test"):
            del st.session_state.test
            st.rerun()


# ---------- stránky ----------
def stranka_dnes():
    st.title("📅 Dnes")
    pl = plan()
    zbyva = (dt.date.fromisoformat(P["konec"]) - DNES).days
    hotovo = len(P["nastudovano"])
    st.progress(hotovo / len(PORADI), text=f"Nastudováno {hotovo} z {len(PORADI)} otázek")
    st.caption(f"Plán končí {dt.date.fromisoformat(P['konec']).strftime('%d. %m. %Y')} "
               f"(za {max(zbyva, 0)} dní). Datum změníte na stránce Pokrok.")

    dnesni = [c for c in PORADI if pl[c] <= DNES and not nastudovano(c)]
    if not dnesni:
        dalsi = next((c for c in PORADI if not nastudovano(c)), None)
        if dalsi is None:
            st.balloons()
            st.success("Všechno je nastudované. Teď opakujte testy a simulujte zkoušku.")
        else:
            st.success("Na dnešek máte splněno. 👏")
            st.write(f"Další téma podle plánu ({pl[dalsi].strftime('%d. %m.')}): **{nazev(dalsi)}**")
            if st.button("Vzít si ho už dnes"):
                st.session_state.dnes_navic = dalsi
                st.rerun()
        if st.session_state.get("dnes_navic") and not nastudovano(st.session_state.dnes_navic):
            dnesni = [st.session_state.dnes_navic]

    if dnesni:
        if len(dnesni) > 1:
            st.warning(f"Čeká na vás {len(dnesni)} témat (včetně nedodělaných z minulých dnů).")
        c = dnesni[0]
        o = PODLE_CISLA[c]
        st.subheader(nazev(c))
        st.caption(o["blok"])
        st.markdown("**Postup:** přečtěte si shrnutí → otevřete celou odpověď → zavřete to a napište si osnovu "
                    "z hlavy (4–6 bodů) → řekněte ji nahlas → udělejte si krátký test.")
        st.markdown("#### Shrnutí")
        st.markdown(o["shrnuti"])
        with st.expander("Celá odpověď včetně rámečků z přednášek"):
            st.markdown(o["plny"])
        col1, col2 = st.columns(2)
        if col1.button("✅ Mám nastudováno", type="primary", use_container_width=True):
            oznac_nastudovano(c)
            st.session_state.pop("dnes_navic", None)
            st.rerun()
        if TESTY_PODLE_TEMATU.get(c) and col2.button("📝 Test z tohoto tématu", use_container_width=True):
            novy_test(f"Test: {nazev(c, True)}", TESTY_PODLE_TEMATU[c], 10)
            st.rerun()

    # denní opakování
    nast = [int(k) for k in P["nastudovano"]]
    if nast:
        st.divider()
        st.markdown("#### 🔁 Denní opakování")
        st.caption("5 otázek z toho, co už máte nastudované – zabere to 2 minuty.")
        if st.button("Spustit opakování"):
            indexy = [i for c in nast for i in TESTY_PODLE_TEMATU.get(c, [])]
            novy_test("Denní opakování", indexy, 5)
            st.rerun()
    zobraz_test()


def stranka_cteni():
    st.title("📖 Čtení")
    hledat = st.text_input("Hledat v podkladech", placeholder="např. výpovědní doba, školská rada…")
    if hledat:
        h = hledat.lower()
        nalez = [c for c in PORADI if h in PODLE_CISLA[c]["plny"].lower() or h in PODLE_CISLA[c]["nazev"].lower()]
        st.caption(f"Nalezeno v {len(nalez)} otázkách")
        moznosti = nalez
    else:
        moznosti = PORADI
    if not moznosti:
        return
    bloky = []
    for c in moznosti:
        if PODLE_CISLA[c]["blok"] not in bloky:
            bloky.append(PODLE_CISLA[c]["blok"])
    blok = st.selectbox("Blok", bloky)
    vyber = [c for c in moznosti if PODLE_CISLA[c]["blok"] == blok]
    c = st.selectbox("Otázka", vyber,
                     format_func=lambda x: ("✅ " if nastudovano(x) else "") + nazev(x, True))
    o = PODLE_CISLA[c]
    st.subheader(nazev(c))
    tab1, tab2 = st.tabs(["Shrnutí", "Celá odpověď"])
    with tab1:
        st.markdown(o["shrnuti"])
    with tab2:
        st.markdown(o["plny"])
    col1, col2 = st.columns(2)
    if not nastudovano(c):
        if col1.button("✅ Označit jako nastudované", use_container_width=True):
            oznac_nastudovano(c)
            st.rerun()
    else:
        col1.caption(f"Nastudováno {P['nastudovano'][str(c)]}")
    if TESTY_PODLE_TEMATU.get(c) and col2.button("📝 Test z tématu", use_container_width=True):
        novy_test(f"Test: {nazev(c, True)}", TESTY_PODLE_TEMATU[c], 10)
        st.rerun()
    zobraz_test()


def stranka_testy():
    st.title("📝 Testy")
    nast = [int(k) for k in P["nastudovano"]]
    z_nast = [i for c in nast for i in TESTY_PODLE_TEMATU.get(c, [])]
    vse = list(range(len(TESTY)))
    chyby = [int(k) for k in P["chyby"]]

    st.markdown(f"Otázek v bance: **{len(TESTY)}**, z nastudovaných témat: **{len(z_nast)}**")
    col1, col2 = st.columns(2)
    if col1.button("Test z nastudovaného (10)", disabled=not z_nast, use_container_width=True):
        novy_test("Test z nastudovaného", z_nast, 10)
        st.rerun()
    if col2.button("Celkový test (20)", use_container_width=True):
        novy_test("Celkový test", vse, 20)
        st.rerun()
    col3, col4 = st.columns(2)
    if col3.button(f"Opakovat chyby ({len(chyby)})", disabled=not chyby, use_container_width=True):
        novy_test("Opakování chyb", chyby, 10)
        st.rerun()
    blok_volba = sorted({o["blok"] for o in OTAZKY})
    blok = col4.selectbox("Test z bloku", ["–"] + blok_volba, label_visibility="collapsed")
    if blok != "–":
        idx = [i for c in PORADI if PODLE_CISLA[c]["blok"] == blok for i in TESTY_PODLE_TEMATU.get(c, [])]
        if st.button(f"Spustit test: {blok}"):
            novy_test(f"Test – {blok}", idx, 15)
            st.rerun()
    if not z_nast:
        st.caption("Test z nastudovaného se zpřístupní, až si označíte první téma jako nastudované.")
    st.divider()
    zobraz_test()


def stranka_pokrok():
    st.title("📊 Pokrok")
    pl = plan()
    hotovo = len(P["nastudovano"])
    st.metric("Nastudováno", f"{hotovo} / {len(PORADI)}")
    if P["vysledky"]:
        posl = P["vysledky"][-10:]
        prumer = round(100 * sum(r["ok"] for r in posl) / max(sum(r["n"] for r in posl), 1))
        st.metric("Úspěšnost posledních 10 testů", f"{prumer} %")
        st.line_chart([round(100 * r["ok"] / max(r["n"], 1)) for r in P["vysledky"]], height=180)

    st.markdown("#### Plán")
    with st.form("plan"):
        start = st.date_input("Začátek studia", dt.date.fromisoformat(P["start"]), format="DD.MM.YYYY")
        konec = st.date_input("Mít vše nastudované do", dt.date.fromisoformat(P["konec"]), format="DD.MM.YYYY")
        if st.form_submit_button("Uložit plán"):
            if konec <= start:
                st.error("Konec musí být po začátku.")
            else:
                P["start"], P["konec"] = start.isoformat(), konec.isoformat()
                st.rerun()
    radky = []
    for c in PORADI:
        stav = "✅ " + P["nastudovano"][str(c)] if nastudovano(c) else ("⏰ po termínu" if pl[c] < DNES else "")
        radky.append({"Den": pl[c].strftime("%d. %m. %Y"), "Otázka": nazev(c, True), "Stav": stav})
    st.dataframe(radky, hide_index=True, use_container_width=True)

    st.markdown("#### Záloha pokroku")
    st.caption("Pokrok se ukládá v tomto prohlížeči. Chcete-li ho přenést do mobilu nebo jiného počítače, "
               "stáhněte zálohu a tam ji nahrajte.")
    st.download_button("⬇️ Stáhnout zálohu", json.dumps(P, ensure_ascii=False, indent=1),
                       file_name=f"pokrok_rs23_{DNES.isoformat()}.json", mime="application/json")
    soubor = st.file_uploader("Nahrát zálohu", type="json")
    if soubor is not None and st.button("Obnovit ze zálohy"):
        try:
            data = json.loads(soubor.read().decode("utf-8"))
            novy = prazdny_pokrok()
            novy.update({k: v for k, v in data.items() if k in novy})
            st.session_state.pokrok = novy
            st.success("Obnoveno.")
            st.rerun()
        except Exception:  # noqa: BLE001
            st.error("Soubor se nepodařilo načíst.")
    with st.expander("Vymazat celý pokrok"):
        if st.button("Opravdu vymazat"):
            st.session_state.pokrok = prazdny_pokrok()
            st.rerun()


def stranka_extra():
    st.title("ℹ️ Zkouška a obhajoba")
    for e in EXTRA:
        with st.expander(e["nazev"], expanded=False):
            st.markdown(e["text"])
    st.markdown("#### 🎲 Simulace zkoušky")
    st.caption("Vylosuje otázku jako u zkoušky. Máte 15 minut na osnovu, pak 10 minut mluvte nahlas.")
    if st.button("Vylosovat otázku"):
        st.session_state.los = random.choice(PORADI)
    if st.session_state.get("los"):
        c = st.session_state.los
        st.subheader(nazev(c))
        with st.expander("Ukázat shrnutí (až po přípravě!)"):
            st.markdown(PODLE_CISLA[c]["shrnuti"])


# ---------- navigace ----------
STRANKY = {"📅 Dnes": stranka_dnes, "📖 Čtení": stranka_cteni, "📝 Testy": stranka_testy,
           "📊 Pokrok": stranka_pokrok, "ℹ️ Zkouška a obhajoba": stranka_extra}
volba = st.sidebar.radio("Menu", list(STRANKY), label_visibility="collapsed")
st.sidebar.caption(f"Nastudováno {len(P['nastudovano'])}/{len(PORADI)}")
STRANKY[volba]()
uloz_pokrok()
