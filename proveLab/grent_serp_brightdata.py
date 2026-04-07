import re
import json
import time
import requests
import argparse
from datetime import datetime

# ========= CONFIG UTENTE =========
BRIGHTDATA_API_TOKEN = "962a81650ca830d2bff3ca0a83ddb38b34b4f794801d3badadfb9c09f28698f5"
ZONE_NAME = "google_reviews_zone"

GOOGLE_MAPS_URL = (
    "https://www.google.com/maps/place/C'era+una+volta/@43.8991308,12.9303496,15z/data=!4m6!3m5!1s0x132d1946413497d9:0xc0cd15802e444a5c!8m2!3d43.9075839!4d12.9107762!16s%2Fg%2F1tkjnmmk?entry=ttu&g_ep=EgoyMDI1MTAwNy4wIKXMDSoASAFQAw%3D%3D"
)

# Limiti e lingua (GL viene rimosso da Google; non usarlo)
MAX_REVIEWS = 10     # quante recensioni vuoi in totale (20 = 1 sola pagina)
PAGE_SIZE   = 20     # Bright Data/Google accettano num<=20
HL = "it"            # lingua interfaccia
ENABLE_PAGINATION = True  # True per andare oltre 20 (costi maggiori!)

# ========= UTILS =========
def extract_fid(url: str) -> str:
    """Estrae un FID/cid in formato 0x...:0x... dall'URL Maps."""
    m = re.search(r"0x[0-9a-fA-F]+:0x[0-9a-fA-F]+", url)
    if not m:
        raise ValueError("Non riesco a ricavare il fid dall'URL di Google Maps.")
    return m.group(0)

def build_reviews_url(fid: str, num: int, start: int, hl: str) -> str:
    """Costruisce la URL Reviews con limite e paginazione. brd_json=1 => JSON parsato."""
    if num > 20:
        num = 20
    return (
        f"https://www.google.com/reviews"
        f"?fid={fid}"
        f"&num={num}"
        f"&start={start}"
        f"&hl={hl}"
        f"&brd_json=1"
    )

def post_brightdata(url: str):
    """Invia la richiesta a Bright Data /request usando la tua zona."""
    payload = {"zone": ZONE_NAME, "url": url, "format": "json"}
    headers = {"Authorization": f"Bearer {BRIGHTDATA_API_TOKEN}", "Content-Type": "application/json"}
    resp = requests.post("https://api.brightdata.com/request", headers=headers, json=payload, timeout=90)
    warn = resp.headers.get("x-brd-serp-warn")
    if warn:
        print(f"⚠️  Avviso Bright Data: {warn}")
    if resp.status_code != 200:
        raise RuntimeError(f"Errore {resp.status_code}: {resp.text[:800]}")
    return resp.json()

def _parse_rating(value):
    """Converte rating in numero (es. '3/5' -> 3.0)."""
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        if "/" in value:
            left, _sep, _right = value.partition("/")
            try:
                return float(left.strip())
            except Exception:
                return None
        try:
            return float(value)
        except Exception:
            return None
    return None

def post_brightdata_with_retry(url: str, retries: int = 3, backoff: float = 2.0):
    """Come post_brightdata, ma con retry su errori temporanei (5xx/429/408 e network)."""
    payload = {"zone": ZONE_NAME, "url": url, "format": "json"}
    headers = {"Authorization": f"Bearer {BRIGHTDATA_API_TOKEN}", "Content-Type": "application/json"}

    last_error = None
    for attempt in range(1, retries + 1):
        try:
            resp = requests.post("https://api.brightdata.com/request", headers=headers, json=payload, timeout=90)
            warn = resp.headers.get("x-brd-serp-warn")
            if warn:
                print(f"Avviso Bright Data: {warn}")
            if resp.status_code == 200:
                return resp.json()
            if resp.status_code >= 500 or resp.status_code in (429, 408):
                last_error = f"Errore {resp.status_code}: {resp.text[:800]}"
                if attempt < retries:
                    time.sleep(backoff * attempt)
                    continue
                raise RuntimeError(last_error)
            raise RuntimeError(f"Errore {resp.status_code}: {resp.text[:800]}")
        except requests.RequestException as e:
            last_error = str(e)
            if attempt < retries:
                time.sleep(backoff * attempt)
                continue
            raise RuntimeError(f"Richiesta fallita definitivamente: {last_error}")

def _extract_reviews_from_response(data: dict):
    """Ritorna la lista di reviews dal payload Bright Data.
    Supporta sia `reviews` diretto, sia `data.reviews`, sia `body` JSON annidato.
    """
    reviews = data.get("reviews")
    if isinstance(reviews, list):
        return reviews
    inner = (data.get("data") or {}).get("reviews")
    if isinstance(inner, list):
        return inner
    body = data.get("body")
    if isinstance(body, str) and body.strip():
        try:
            body_json = json.loads(body)
            inner2 = body_json.get("reviews")
            if isinstance(inner2, list):
                return inner2
        except Exception:
            pass
    return []

def select_review_fields(r: dict) -> dict:
    """Seleziona solo i campi richiesti: autore, rating, text, data."""
    autore = (
        r.get("author")
        or (r.get("user") or {}).get("name")
        or (r.get("reviewer") or {}).get("display_name")
    )
    rating_raw = r.get("rating") or r.get("stars") or r.get("score")
    rating = _parse_rating(rating_raw)
    text = r.get("text") or r.get("comment") or r.get("snippet") or r.get("review_text")
    data_field = (
        r.get("date")
        or r.get("time")
        or r.get("publish_time")
        or r.get("review_date")
        or r.get("created")
    )
    return {"autore": autore, "rating": rating, "text": text, "data": data_field}

def normalize_review(r: dict, place_fid: str, place_url: str) -> dict:
    """Mappa i campi possibili in uno schema coerente."""
    # fonti alternative dei campi (Bright Data a volte usa nomi diversi)
    author = r.get("author") or (r.get("user") or {}).get("name")
    author_url = r.get("author_url") or (r.get("user") or {}).get("link")
    author_photo = r.get("author_photo") or (r.get("user") or {}).get("thumbnail")
    rating = r.get("rating") or r.get("stars") or r.get("score")
    text = r.get("text") or r.get("snippet") or r.get("review_text") or ""
    lang = r.get("language") or r.get("lang")
    publish_time = r.get("date") or r.get("relative_time") or r.get("time")
    review_id = r.get("review_id") or r.get("id")
    thumbs_up = r.get("likes") or r.get("thumbs_up_count") or 0

    # eventuale risposta del proprietario
    owner_resp = r.get("owner_response") or r.get("reply")
    owner_response = None
    if isinstance(owner_resp, dict):
        owner_response = {
            "text": owner_resp.get("text"),
            "time": owner_resp.get("time") or owner_resp.get("date"),
        }
    elif isinstance(owner_resp, str):
        owner_response = {"text": owner_resp, "time": None}

    images = r.get("images") or r.get("photos") or []
    if isinstance(images, dict):
        # talvolta { "urls": [...] }
        images = images.get("urls") or []

    return {
        "review_id": review_id,
        "author_name": author,
        "author_url": author_url,
        "author_photo": author_photo,
        "rating": rating,
        "text": text,
        "text_length": len(text) if isinstance(text, str) else None,
        "language": lang,
        "publish_time_raw": publish_time,   # spesso è "2 settimane fa" -> la lascio raw
        "thumbs_up": thumbs_up,
        "owner_response": owner_response,
        "images": images,
        "platform": "google",
        "place_fid": place_fid,
        "place_url": place_url,
        "scraped_at": datetime.utcnow().isoformat() + "Z",
    }

# ========= MAIN =========
def _legacy_main():
    fid = extract_fid(GOOGLE_MAPS_URL)
    print(f"🔎 FID: {fid}")

    collected = []
    start = 0
    target = min(MAX_REVIEWS, PAGE_SIZE) if not ENABLE_PAGINATION else MAX_REVIEWS

    while True:
        remaining = target - len(collected)
        if remaining <= 0:
            break
        num = min(PAGE_SIZE, remaining)
        url = build_reviews_url(fid, num=num, start=start, hl=HL)
        print(f"⏳ Scarico pagina (start={start}, num={num})…")
        try:
            data = post_brightdata_with_retry(url)
        except RuntimeError as e:
            print(f"Errore nel recupero (start={start}): {e}. Termino e salvo i dati raccolti.")
            break

        # raw non salvato su richiesta

        reviews = data.get("reviews") or data.get("data", {}).get("reviews") or []
        print(f"📦 Ricevute {len(reviews)} recensioni")
        if not reviews:
            break

        for r in reviews:
            collected.append(normalize_review(r, place_fid=fid, place_url=GOOGLE_MAPS_URL))
            if len(collected) >= target:
                break

        # fermati alla prima pagina se la paginazione è disattivata
        if not ENABLE_PAGINATION:
            break

        start += PAGE_SIZE
        time.sleep(1.0)  # micro–throttle per educazione

    result = {
        "place_fid": fid,
        "place_url": GOOGLE_MAPS_URL,
        "count": len(collected),
        "reviews": collected,
        "generated_at": datetime.utcnow().isoformat() + "Z",
    }

    with open("reviews_clean.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"✅ Salvato JSON elaborato in reviews_clean.json (count={len(collected)})")

def main():
    parser = argparse.ArgumentParser(description="Scarica e seleziona recensioni (autore, rating, text, data)")
    parser.add_argument("--count", "-n", type=int, default=None, help="Numero di recensioni desiderate")
    args = parser.parse_args()

    fid = extract_fid(GOOGLE_MAPS_URL)
    print(f"FID: {fid}")

    selected_collected = []
    start = 0
    fetched_total = 0  # quante recensioni RAW abbiamo scaricato/processato finora
    # Se specificato da CLI, usa quello; altrimenti fallback alla config
    target = args.count if args.count is not None else (min(MAX_REVIEWS, PAGE_SIZE) if not ENABLE_PAGINATION else MAX_REVIEWS)

    while True:
        remaining_to_fetch = target - fetched_total
        if remaining_to_fetch <= 0:
            break
        num = min(PAGE_SIZE, remaining_to_fetch)
        url = build_reviews_url(fid, num=num, start=start, hl=HL)
        print(f"Scarico pagina (start={start}, num={num})")
        try:
            data = post_brightdata_with_retry(url)
        except RuntimeError as e:
            print(f"Errore nel recupero (start={start}): {e}. Termino e salvo i dati raccolti.")
            break

        # raw non salvato su richiesta

        reviews = _extract_reviews_from_response(data)
        print(f"Ricevute {len(reviews)} recensioni")
        if not reviews:
            break

        for r in reviews:
            # Conta sempre sul totale "scaricato", a prescindere dal filtro
            fetched_total += 1
            sel = select_review_fields(r)
            # tieni solo recensioni con tutti e 4 i campi
            if sel.get("autore") and sel.get("rating") is not None and sel.get("text") and sel.get("data"):
                selected_collected.append(sel)
            if fetched_total >= target:
                break

        # fermati alla prima pagina se la paginazione è disattivata
        if not ENABLE_PAGINATION:
            break

        # Avanza l'offset di quanto hai richiesto nella pagina corrente
        start += num
        time.sleep(1.0)

    out_path = "reviews_selected.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(selected_collected, f, ensure_ascii=False, indent=2)

    print(f"Salvato JSON in {out_path} (count={len(selected_collected)})")

if __name__ == "__main__":
    main()
