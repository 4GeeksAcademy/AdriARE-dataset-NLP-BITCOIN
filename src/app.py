from utils import db_connect
engine = db_connect()
# NOTEBOOK 1 — Data Collection (NewsAPI)
# Estilo: limpio, directo, sin florituras

import os
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv

# ---------------------------------------------
# CONFIG
# ---------------------------------------------
load_dotenv()
API_KEY = os.getenv("NEWSAPI_KEY")

BASE_URL = "https://newsapi.org/v2/everything"

# Temas a consultar
TOPICS = [
    "bitcoin",
    "nvidia",
    "artificial intelligence",
]

# Rango temporal inicial (MVP: 7 días)
DAYS = 30
from_date = (datetime.today() - timedelta(days=DAYS)).strftime('%Y-%m-%d')
to_date = datetime.today().strftime('%Y-%m-%d')

# ---------------------------------------------
# FUNCION PARA EXTRAER NOTICIAS
# ---------------------------------------------
def get_news(query, from_date, to_date):
    params = {
        "q": query,
        "from": from_date,
        "to": to_date,
        "language": "en",
        "sortBy": "relevancy",
        "apiKey": API_KEY
    }

    r = requests.get(BASE_URL, params=params)
    data = r.json()

    if data.get("status") != "ok":
        return pd.DataFrame()

    articles = data.get("articles", [])

    df = pd.DataFrame([{
        "topic": query,
        "title": a.get("title"),
        "description": a.get("description"),
        "publishedAt": a.get("publishedAt")
    } for a in articles])

    return df

# ---------------------------------------------
# DESCARGA DE NOTICIAS
# ---------------------------------------------
news_frames = []

for topic in TOPICS:
    df = get_news(topic, from_date, to_date)
    news_frames.append(df)

news_df = pd.concat(news_frames, ignore_index=True)

# ---------------------------------------------
# LIMPIEZA MINIMA
# ---------------------------------------------
# Drop only if column exists
if "title" in news_df.columns:
    news_df.dropna(subset=["title"], inplace=True)
news_df["publishedAt"] = pd.to_datetime(news_df["publishedAt"]).dt.date

# ---------------------------------------------
# GUARDAR CSV
# ---------------------------------------------
news_df.to_csv("news_raw.csv", index=False)

news_df.head()
