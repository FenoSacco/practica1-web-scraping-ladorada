import requests
from bs4 import BeautifulSoup
import pandas as pd
from datetime import date
import re

url = "https://www.inmobiliarialadorada.es/advanced-search/?property_action_category%5B%5D=comprar&property_category%5B%5D=&property_city=cambrils-ciudad-y-puerto&referencia=&price_low=0&price_max=1500000"

headers = {
    "User-Agent": "Mozilla/5.0"
}

response = requests.get(url, headers=headers, timeout=20)
soup = BeautifulSoup(response.text, "html.parser")

anuncios = soup.select(".property_listing.property_card_default")

print("Código de estado:", response.status_code)
print("Cantidad de anuncios:", len(anuncios))

datos = []

for anuncio in anuncios:
    # Título real desde la imagen
    img_tag = anuncio.select_one("img")
    titulo = img_tag["alt"].strip() if img_tag and img_tag.has_attr("alt") else ""

    # Enlace real a la ficha del inmueble
    enlace_tag = anuncio.select_one('a[target="_self"]')
    url_anuncio = enlace_tag["href"] if enlace_tag and enlace_tag.has_attr("href") else ""

    # Precio
    precio_tag = anuncio.select_one(".listing_unit_price_wrapper")
    precio = precio_tag.get_text(" ", strip=True) if precio_tag else ""

    # Ubicación real: zona + ciudad
    ubicacion_tag = anuncio.select_one(".property_location_image")
    if ubicacion_tag:
        enlaces_ubicacion = ubicacion_tag.select("a")
        ubicacion = ", ".join([a.get_text(" ", strip=True) for a in enlaces_ubicacion])
    else:
        ubicacion = ""

    # Texto bruto del anuncio por si hay que rescatar datos numéricos
    texto_anuncio = anuncio.get_text(" ", strip=True)

    habitaciones = ""
    banos = ""
    metros_m2 = ""

    # Intento simple para encontrar patrones tipo "2 1 71 m 2"
    patron = re.search(r'(\d+)\s+(\d+)\s+(\d+)\s*m\s*2', texto_anuncio)
    if patron:
        habitaciones = patron.group(1)
        banos = patron.group(2)
        metros_m2 = patron.group(3)

    datos.append({
        "titulo": titulo,
        "precio": precio,
        "ubicacion": ubicacion,
        "metros_m2": metros_m2,
        "habitaciones": habitaciones,
        "banos": banos,
        "url_anuncio": url_anuncio,
        "fecha_extraccion": str(date.today())
    })

df = pd.DataFrame(datos)
filtro_excluir = df["titulo"].str.contains(
    "VENDIDO|Reservado|RESERVADO|parking|licencia turística",
    case=False,
    na=False
)

df = df[~filtro_excluir].copy()
print("\nVista previa del dataset:")
print(df.head(5))
filtro_excluir = df["titulo"].str.contains(
    "VENDIDO|Reservado|RESERVADO|parking|licencia turística",
    case=False,
    na=False
)

df = df[~filtro_excluir].copy()
df.to_csv("data/dataset.csv", index=False, encoding="utf-8-sig", sep=";")

print("\nCSV generado en: data/dataset.csv")