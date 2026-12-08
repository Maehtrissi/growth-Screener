"""Tickerlisten für den Screener.

S&P 500 und Nasdaq 100 werden bei jedem Lauf frisch von Wikipedia geladen.
Schweiz und Europa sind fest hinterlegt (Yahoo-Finance-Kürzel).
"""

import re
from pathlib import Path
from io import StringIO

import pandas as pd
import requests

HEADERS = {"User-Agent": "Mozilla/5.0 (growth-screener; GitHub Actions)"}


def _wiki_tables(url):
    html = requests.get(url, headers=HEADERS, timeout=30).text
    return pd.read_html(StringIO(html))


def _yahoo(symbol):
    # Wikipedia schreibt BRK.B, Yahoo erwartet BRK-B
    return str(symbol).strip().replace(".", "-")


TICKER_RE = re.compile(r"^[A-Z]{1,5}([.\-][A-Z])?$")


def _clean(values):
    return [_yahoo(v) for v in values.dropna().astype(str).str.strip() if TICKER_RE.match(v.strip())]


def _ticker_column(url, min_rows):
    """Sucht in den Tabellen der Seite die Spalte mit den Tickern.

    1. Spaltenname enthält «Ticker» oder «Symbol»
    2. sonst: erste Zeile enthält «Ticker»/«Symbol» (Kopf als Datenzeile eingelesen)
    3. sonst: Spalte, in der fast alle Werte wie Ticker aussehen
    """
    all_tables = _wiki_tables(url)
    tables = [t for t in all_tables if len(t) >= min_rows]
    print(f"  {url.rsplit('/', 1)[-1]}: {len(all_tables)} Tabellen, gross genug:",
          [(len(t), list(map(str, t.columns))[:4]) for t in tables])
    for t in tables:
        cols = [" ".join(map(str, c)) if isinstance(c, tuple) else str(c) for c in t.columns]
        for i, name in enumerate(cols):
            if re.search(r"ticker|symbol", name, re.I):
                return _clean(t.iloc[:, i])
    for t in tables:
        first = t.iloc[0].astype(str)
        for i, cell in enumerate(first):
            if re.search(r"ticker|symbol", cell, re.I):
                return _clean(t.iloc[1:, i])
    for t in tables:
        for i in range(t.shape[1]):
            found = _clean(t.iloc[:, i])
            if len(found) >= 0.9 * len(t):
                return found
    return []


def sp500():
    return _ticker_column("https://en.wikipedia.org/wiki/List_of_S%26P_500_companies", 400)


def nasdaq100():
    return _ticker_column("https://en.wikipedia.org/wiki/Nasdaq-100", 90)


def sp400():
    return _ticker_column("https://en.wikipedia.org/wiki/List_of_S%26P_400_companies", 300)


def sp600():
    return _ticker_column("https://en.wikipedia.org/wiki/List_of_S%26P_600_companies", 400)


# Reserve, falls Wikipedia nicht gelesen werden kann (Stand Ende 2026, ungefähr)
NASDAQ100_FALLBACK = """
AAPL MSFT NVDA AMZN GOOGL GOOG META AVGO TSLA COST NFLX PLTR ASML AMD CSCO TMUS AZN LIN
INTU PEP ISRG TXN QCOM BKNG AMGN ADBE AMAT HON SHOP GILD PANW ARM LRCX MU ADP CMCSA ADI
KLAC APP MELI INTC VRTX SBUX CRWD CEG MSTR CTAS DASH ORLY MDLZ PDD FTNT ABNB MAR SNPS CDNS
REGN ADSK MNST AEP CSX WDAY PYPL CHTR ROP PCAR TRI NXPI AXON IDXX FAST PAYX ROST KDP DDOG
EXC XEL ZS FANG CCEP TEAM VRSK CTSH BKR EA GEHC TTWO ODFL KHC LULU CSGP MCHP DXCM CDW ANSS
BIIB ON GFS WBD MDB TTD
""".split()

# Beliebte Auslandsaktien (ADRs) und weitere bekannte US-Titel ausserhalb der grossen Indizes
OTHERS = """
ABEV AEM AFRM AG AI AMC APA ARM ASTS BABA BBD BBVA BEKE BHP BIDU BIRK BP BTI CAVA CDE
CELH CHWY CLSK COIN CPNG CRCL CRWV DB DEO DHT DKNG DOCN DUOL ECO ELF EQNR ETSY EXK FNV FRO
FSM GAP GME GOGL GOLD GRAB GTLB HDB HIMS HL HMC HOOD HUT IBN INFY ING INSW IONQ ITUB JD
KGC LI LYFT MAG MARA MELI MUFG NBIS NEM NET NIO NMR NU NVO NVS OKTA ONON OSCR PAAS PAGS
PATH PBR PDD PINS RBLX RGTI RIO RIOT RKLB ROKU S SAN SBLK SE SHEL SMFG SNAP SNOW SOFI SONY
SOUN SPOT STNE STNG SVM TASK TCOM TEVA TM TNK TOST TROW TSM TTE TWLO U UBS UL UPST VALE
VICR W WIT WPM XP XPEV ZIM
""".split()

SWITZERLAND = [s + ".SW" for s in """
NESN NOVN RO UBSG ZURN ABBN CFR SIKA HOLN LONN ALC GIVN PGHN SREN SCMN LOGN
KNIN GEBN SLHN SOON STMN SGSN
ADEN HBAN BARN BAER CLN EMSN GALD VACN SCHP SPSN TEMN SUN FHZN LISN LISP
SDZ BKW AMS BCVN DOKA IFCN BUCN SFSN GF SIGN MOVE YPSN COTN BEAN TECN DAE
INRN ALLN VONN ARYN SQN ZEHN KARN ACLN BANB SRAIL DESN BCHN VZN MEDX
""".split()]

EUROPE = (
    [s + ".DE" for s in """SAP SIE ALV DTE MBG BMW BAS BAYN MUV2 IFX ADS DB1 DBK RWE EOAN
        VOW3 DHL HEN3 MRK RHM ENR MTX SY1 HNR1 BEI CBK P911 ZAL VNA SHL QIA CON HEI""".split()]
    + [s + ".PA" for s in """MC OR RMS TTE SAN AIR SU AI BNP CS DG EL KER SAF RI BN CAP DSY
        ENGI ACA GLE ORA SGO VIE HO ML PUB LR STMPA BVI TEP""".split()]
    + [s + ".AS" for s in """ASML PRX INGA ADYEN HEIA AD PHIA WKL ASM BESI UMG MT RAND NN
        ABN KPN""".split()]
    + [s + ".L" for s in """AZN SHEL HSBA ULVR BP GSK RIO REL DGE BATS LSEG NG BARC LLOY RR
        CPG EXPN GLEN AAL PRU HLN BA TSCO VOD NWG III STAN IHG SGE ADM SMIN HLMA
        AUTO RMV ITRK""".split()]
    + [s + ".MC" for s in "ITX IBE SAN BBVA AMS FER CABK TEF REP AENA".split()]
    + [s + ".MI" for s in "ENEL ISP UCG ENI RACE STLAM G PRY MONC MB TRN".split()]
    + [s + ".CO" for s in """NOVO-B DSV MAERSK-B ORSTED VWS CARL-B GMAB COLO-B PNDORA
        NSIS-B""".split()]
    + [s + ".ST" for s in """ATCO-A INVE-B VOLV-B ERIC-B ASSA-B SAND HEXA-B EVO SEB-A
        SHB-A EQT ESSITY-B EPI-A NIBE-B ADDT-B LIFCO-B""".split()]
    + [s + ".OL" for s in "EQNR DNB NHY TEL MOWI YAR KOG".split()]
    + [s + ".HE" for s in "NOKIA NDA-FI KNEBV SAMPO UPM NESTE WRT1V".split()]
    + [s + ".BR" for s in "ABI UCB KBC ARGX".split()]
)


def extra_tickers():
    """Zusätzliche Kürzel (z. B. aus dem Portfolio), eine pro Zeile in extra_tickers.txt."""
    path = Path(__file__).with_name("extra_tickers.txt")
    if not path.exists():
        return []
    return [t.strip() for t in path.read_text().split() if t.strip()]


def all_tickers():
    """Gibt {ticker: [indizes]} zurück."""
    groups = {"S&P 500": [], "Nasdaq 100": [], "US Mid & Small": [], "Schweiz": SWITZERLAND,
              "Europa": EUROPE, "Weitere": sorted(set(OTHERS) | set(extra_tickers()))}
    for fn in (sp400, sp600):
        try:
            groups["US Mid & Small"] += fn()
        except Exception as exc:  # noqa: BLE001
            print(fn.__name__, "konnte nicht geladen werden:", exc)
    try:
        groups["S&P 500"] = sp500()
    except Exception as exc:  # noqa: BLE001
        print("S&P 500 konnte nicht geladen werden:", exc)
    try:
        groups["Nasdaq 100"] = nasdaq100()
    except Exception as exc:  # noqa: BLE001
        print("Nasdaq 100 konnte nicht geladen werden:", exc)
    if not groups["Nasdaq 100"]:
        print("Nasdaq 100 nicht erkannt, nehme die hinterlegte Liste.")
        groups["Nasdaq 100"] = NASDAQ100_FALLBACK

    result = {}
    for name, tickers in groups.items():
        print(f"{name}: {len(tickers)} Ticker")
        for t in tickers:
            result.setdefault(t, [])
            if name not in result[t]:
                result[t].append(name)
    return result
