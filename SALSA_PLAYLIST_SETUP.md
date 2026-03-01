# Salsa Playlist Creator — Setup Guide

Creates a YouTube playlist with **~170 of the best salsa songs of all time**
(well over 7 hours of music) directly on your YouTube channel.

---

## Step 1 — Install Python dependencies

```bash
pip install -r requirements.txt
```

---

## Step 2 — Get a YouTube Data API key (one-time setup)

1. Go to <https://console.cloud.google.com/>
2. Create a new project (e.g. *SalsaPlaylist*).
3. In the left menu go to **APIs & Services → Library**.
4. Search for **YouTube Data API v3** and click **Enable**.
5. Go to **APIs & Services → Credentials → Create Credentials → OAuth client ID**.
6. Choose **Desktop app**, give it any name, click **Create**.
7. Click **Download JSON** and save the file as **`client_secrets.json`**
   in the same folder as this script.

---

## Step 3 — Run the script

```bash
python create_salsa_playlist.py
```

- A browser window will open asking you to log in with your Google account
  and grant permission.
- The script will search YouTube for each song and add it to the playlist.
- Progress is saved automatically in `salsa_playlist_progress.json` so you
  can resume if the API quota runs out.

---

## What gets added

| Region / Style | Artists |
|---|---|
| Cuba clásica | Benny Moré, Arsenio Rodríguez, Sonora Matancera, Compay Segundo, Buena Vista Social Club |
| Cuba moderna | Los Van Van, NG La Banda, Issac Delgado, Charanga Habanera |
| Cuba (Cuatro Cargy) | Chan Chan, De Camino a la Vereda, El Cuarto de Tula |
| Nueva York (Fania) | Celia Cruz, Willie Colón, Héctor Lavoe, Rubén Blades, Tito Puente, Fania All Stars |
| Puerto Rico | El Gran Combo, Sonora Ponceña, Roberto Roena, Gilberto Santa Rosa, Víctor Manuelle |
| Venezuela | Oscar D'León |
| Colombia | Grupo Niche, Guayacán, Joe Arroyo |
| Salsa romántica | Marc Anthony, Eddie Santiago, La India, Willie Chirino, Eddie Palmieri |

---

## Quota notes

The free YouTube Data API allows ~10 000 units per day.
Each song costs ~150 units (search + insert).
With 170 songs that's ~25 500 units — split over **2 days** if needed.
The script skips songs already added, so just re-run the next day.
