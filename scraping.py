"""
Web Scraping de 4 URLs con Python
Librerias: requests, beautifulsoup4, pandas, lxml
Instalar con: pip install requests beautifulsoup4 pandas lxml
"""

import os
import json
import time

import requests
from bs4 import BeautifulSoup
import pandas as pd


# Carpeta de salida para todos los archivos generados
OUTPUT_DIR = "resultados"
os.makedirs(OUTPUT_DIR, exist_ok=True)

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


# -----------------------------------------------------------------------------
# 1. SCRAPETHISSITE - Hockey Teams (con paginacion)
# -----------------------------------------------------------------------------

def scrape_hockey_teams(max_pages=3):
    """
    Extrae estadisticas de equipos NHL desde scrapethissite.com/pages/forms/
    Maneja paginacion automaticamente.
    """
    print("\n" + "=" * 60)
    print("1. HOCKEY TEAMS - ScrapeThisSite (Forms & Paginacion)")
    print("=" * 60)

    base_url = "https://www.scrapethissite.com/pages/forms/"
    all_teams = []

    for page in range(1, max_pages + 1):
        url = f"{base_url}?page_num={page}"
        print(f"  -> Scraping pagina {page}: {url}")

        response = requests.get(url, headers=HEADERS, timeout=10)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "lxml")
        rows = soup.select("tr.team")

        for row in rows:
            all_teams.append({
                "Equipo":          row.select_one("td.name").text.strip(),
                "Anio":            row.select_one("td.year").text.strip(),
                "Victorias":       row.select_one("td.wins").text.strip(),
                "Derrotas":        row.select_one("td.losses").text.strip(),
                "OT Losses":       row.select_one("td.ot-losses").text.strip(),
                "Win %":           row.select_one("td.pct").text.strip(),
                "Goles a Favor":   row.select_one("td.gf").text.strip(),
                "Goles en Contra": row.select_one("td.ga").text.strip(),
                "+/-":             row.select_one("td.diff").text.strip(),
            })

        time.sleep(0.5)

    df = pd.DataFrame(all_teams)
    print(f"\n  Total registros extraidos: {len(df)}")
    print(df.head(5).to_string(index=False))

    output_path = os.path.join(OUTPUT_DIR, "hockey_teams.csv")
    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"\n  Guardado en: {output_path}")
    return df


# -----------------------------------------------------------------------------
# 2. SCRAPETHISSITE - Countries of the World (Pagina simple)
# -----------------------------------------------------------------------------

def scrape_countries():
    """
    Extrae nombre, capital, poblacion y area de los 250 paises del mundo
    desde scrapethissite.com/pages/simple/
    """
    print("\n" + "=" * 60)
    print("2. COUNTRIES OF THE WORLD - ScrapeThisSite (Simple)")
    print("=" * 60)

    url = "https://www.scrapethissite.com/pages/simple/"
    print(f"  -> Scraping: {url}")

    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    countries_raw = soup.find_all("div", class_="col-md-4 country")

    countries = []
    for country in countries_raw:
        name       = country.find("h3", class_="country-name")
        capital    = country.find("span", class_="country-capital")
        population = country.find("span", class_="country-population")
        area       = country.find("span", class_="country-area")

        countries.append({
            "Pais":       name.text.strip()       if name       else "",
            "Capital":    capital.text.strip()    if capital    else "",
            "Poblacion":  population.text.strip() if population else "",
            "Area (km2)": area.text.strip()       if area       else "",
        })

    df = pd.DataFrame(countries)
    print(f"\n  Total paises extraidos: {len(df)}")
    print(df.head(5).to_string(index=False))

    output_path = os.path.join(OUTPUT_DIR, "countries.csv")
    df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"\n  Guardado en: {output_path}")
    return df


# -----------------------------------------------------------------------------
# 3. WIKIPEDIA EN ESPANOL - Portada
# -----------------------------------------------------------------------------

def scrape_wikipedia_es():
    """
    Extrae secciones principales de la Portada de Wikipedia en espanol.
    """
    print("\n" + "=" * 60)
    print("3. WIKIPEDIA EN ESPANOL - Portada")
    print("=" * 60)

    url = "https://es.wikipedia.org/wiki/Wikipedia:Portada"
    print(f"  -> Scraping: {url}")

    response = requests.get(url, headers=HEADERS, timeout=10)
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "lxml")
    resultado = {}

    # Articulo destacado
    destacado = soup.find("div", id="mp-upper")
    if destacado:
        resultado["articulo_destacado"] = destacado.get_text(
            separator=" ", strip=True
        )[:500]

    # En las noticias
    noticias = soup.find("div", id="mp-right")
    if noticias:
        items = noticias.find_all("li")
        resultado["noticias"] = [i.get_text(strip=True)[:150] for i in items[:6]]

    # Efemerides y otros bloques
    efem = soup.find("div", id="mp-lower")
    if efem:
        items = efem.find_all("li")
        resultado["efemerides"] = [i.get_text(strip=True)[:150] for i in items[:6]]

    # Fallback: extraer todos los h2 de la portada
    if not resultado:
        secciones = soup.find_all("h2")
        resultado["secciones"] = [s.get_text(strip=True) for s in secciones]

    print(f"\n  Secciones extraidas: {list(resultado.keys())}")
    for sec, val in resultado.items():
        print(f"\n  [{sec.upper()}]")
        if isinstance(val, list):
            for item in val:
                print(f"     - {item[:120]}")
        else:
            print(f"     {val[:300]}")

    output_path = os.path.join(OUTPUT_DIR, "wikipedia_portada.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)
    print(f"\n  Guardado en: {output_path}")
    return resultado


# -----------------------------------------------------------------------------
# 4. YAHOO FINANCE - Stocks Mas Activos
# -----------------------------------------------------------------------------

def scrape_yahoo_finance():
    """
    Extrae la tabla de acciones mas activas de Yahoo Finance.
    Si el HTML no contiene la tabla (renderizado por JS), usa la API publica.
    """
    print("\n" + "=" * 60)
    print("4. YAHOO FINANCE - Stocks Mas Activos")
    print("=" * 60)

    url_html = "https://finance.yahoo.com/markets/stocks/most-active/"
    print(f"  -> Intentando scraping HTML: {url_html}")

    stocks = []
    try:
        response = requests.get(url_html, headers=HEADERS, timeout=15)
        soup = BeautifulSoup(response.text, "lxml")

        table = soup.find("table")
        if table:
            rows = table.find_all("tr")[1:]
            for row in rows:
                cols = row.find_all("td")
                if len(cols) >= 5:
                    stocks.append({
                        "Simbolo":  cols[0].text.strip(),
                        "Nombre":   cols[1].text.strip(),
                        "Precio":   cols[2].text.strip(),
                        "Cambio":   cols[3].text.strip(),
                        "Cambio %": cols[4].text.strip(),
                        "Volumen":  cols[5].text.strip() if len(cols) > 5 else "",
                    })
            print(f"  Extraidos {len(stocks)} stocks desde HTML")
        else:
            print("  Tabla no encontrada en HTML (Yahoo usa JS rendering)")
            print("  -> Usando API publica de Yahoo Finance como fallback...")
            stocks = _yahoo_api_fallback()

    except Exception as e:
        print(f"  Error en scraping HTML: {e}")
        print("  -> Usando API publica de Yahoo Finance como fallback...")
        stocks = _yahoo_api_fallback()

    df = pd.DataFrame(stocks)
    if not df.empty:
        print(f"\n  Total acciones extraidas: {len(df)}")
        print(df.head(10).to_string(index=False))

        output_path = os.path.join(OUTPUT_DIR, "yahoo_most_active.csv")
        df.to_csv(output_path, index=False, encoding="utf-8")
        print(f"\n  Guardado en: {output_path}")

    return df


def _yahoo_api_fallback():
    """
    Usa la API publica de Yahoo Finance para obtener los stocks mas activos.
    """
    url = (
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved"
        "?scrIds=most_actives&count=25&lang=en-US&region=US&formatted=false"
    )
    headers = {**HEADERS, "Accept": "application/json"}

    try:
        response = requests.get(url, headers=headers, timeout=15)
        data = response.json()
        quotes = (
            data.get("finance", {})
                .get("result", [{}])[0]
                .get("quotes", [])
        )

        stocks = []
        for q in quotes:
            stocks.append({
                "Simbolo":       q.get("symbol", ""),
                "Nombre":        q.get("shortName", ""),
                "Precio":        q.get("regularMarketPrice", ""),
                "Cambio":        q.get("regularMarketChange", ""),
                "Cambio %":      round(q.get("regularMarketChangePercent", 0), 2),
                "Volumen":       q.get("regularMarketVolume", ""),
                "Capitalizacion": q.get("marketCap", ""),
                "P/E Ratio":     q.get("trailingPE", "N/A"),
            })
        return stocks

    except Exception as e:
        print(f"  Error en API fallback: {e}")
        return []


# -----------------------------------------------------------------------------
# MAIN - Ejecutar todos los scrapers
# -----------------------------------------------------------------------------

if __name__ == "__main__":
    print("\nINICIANDO SCRAPING DE 4 URLs")
    print(f"Archivos guardados en la carpeta: {OUTPUT_DIR}/")
    print("Librerias requeridas: pip install requests beautifulsoup4 pandas lxml")

    # 1. Hockey Teams (primeras 3 paginas; cambiar max_pages=24 para todas)
    df_hockey = scrape_hockey_teams(max_pages=3)

    # 2. Countries of the World
    df_countries = scrape_countries()

    # 3. Wikipedia en Espanol
    wiki_data = scrape_wikipedia_es()

    # 4. Yahoo Finance - Most Active Stocks
    df_yahoo = scrape_yahoo_finance()

    print("\n" + "=" * 60)
    print("SCRAPING COMPLETADO")
    print(f"  Todos los archivos guardados en: {OUTPUT_DIR}/")
    print(f"  - {OUTPUT_DIR}/hockey_teams.csv")
    print(f"  - {OUTPUT_DIR}/countries.csv")
    print(f"  - {OUTPUT_DIR}/wikipedia_portada.json")
    print(f"  - {OUTPUT_DIR}/yahoo_most_active.csv")
    print("=" * 60)