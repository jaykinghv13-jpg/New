#!/usr/bin/env python3
"""
create_salsa_playlist.py
========================
Creates a YouTube playlist with the best salsa songs of all time
(at least 7 hours of music) on the authenticated user's YouTube channel.

Requirements
------------
    pip install -r requirements.txt

Authentication
--------------
1. Go to https://console.cloud.google.com/
2. Create a project and enable the "YouTube Data API v3"
3. Create OAuth 2.0 credentials (Desktop App type)
4. Download the credentials JSON and save it as `client_secrets.json`
   in the same directory as this script.
5. Run the script — a browser window will open for you to log in and
   grant permission to your YouTube account.

Usage
-----
    python create_salsa_playlist.py

The script will:
  - Create a new public playlist called
    "Las Mejores Canciones de Salsa de Todos los Tiempos"
  - Search YouTube for each song in the curated list
  - Add the best result for each song to the playlist
  - Save progress so you can resume if the API quota is exceeded

Quota notes
-----------
The YouTube Data API has a daily quota of 10,000 units.
  - search.list        = 100 units each
  - playlistItems.insert =  50 units each
With ~170 songs the total is ~25,500 units. If you hit the limit,
wait until midnight Pacific Time and re-run — already-added songs
are skipped automatically thanks to the progress file.
"""

import json
import os
import sys
import time

import google_auth_oauthlib.flow
import googleapiclient.discovery
import googleapiclient.errors
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials

# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

PLAYLIST_TITLE = "Las Mejores Canciones de Salsa de Todos los Tiempos"
PLAYLIST_DESCRIPTION = (
    "Una colección de las mejores canciones de salsa de todos los tiempos. "
    "Salsa cubana, salsa neoyorkina, salsa romántica y mucho más. "
    "Más de 7 horas de pura música para bailar. "
    "Artistas: Celia Cruz, Willie Colón, Héctor Lavoe, Rubén Blades, "
    "Marc Anthony, Tito Puente, Oscar D'León, Gilberto Santa Rosa, "
    "Fania All Stars, Los Van Van, NG La Banda, Buena Vista Social Club y más."
)
PLAYLIST_PRIVACY = "public"   # "public", "private", or "unlisted"

CLIENT_SECRETS_FILE = "client_secrets.json"
TOKEN_FILE = "token.json"
SCOPES = ["https://www.googleapis.com/auth/youtube"]

API_SERVICE_NAME = "youtube"
API_VERSION = "v3"

MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds between retries

# ---------------------------------------------------------------------------
# Curated salsa song list  (~170 tracks — well over 7 hours)
# Format: ("Song title", "Artist")
# ---------------------------------------------------------------------------

SALSA_SONGS = [
    # ── CELIA CRUZ ──────────────────────────────────────────────────────────
    ("La Vida Es Un Carnaval", "Celia Cruz"),
    ("Quimbara", "Celia Cruz"),
    ("Bemba Colorá", "Celia Cruz"),
    ("La Negra Tiene Tumbao", "Celia Cruz"),
    ("Ríe y Llora", "Celia Cruz"),
    ("Azúcar Negra", "Celia Cruz"),
    ("Caramelo", "Celia Cruz"),
    ("Cucala", "Celia Cruz"),
    ("Son con Guaguancó", "Celia Cruz"),
    ("El Yerberito Moderno", "Celia Cruz"),
    ("Celia y Tito", "Celia Cruz Tito Puente"),

    # ── WILLIE COLÓN & HÉCTOR LAVOE ─────────────────────────────────────────
    ("El Todopoderoso", "Héctor Lavoe"),
    ("Juanito Alimaña", "Héctor Lavoe"),
    ("El Cantante", "Héctor Lavoe"),
    ("Mi Gente", "Héctor Lavoe"),
    ("Aguanile", "Willie Colón Héctor Lavoe"),
    ("Rompe Saraguey", "Willie Colón Héctor Lavoe"),
    ("La Murga", "Willie Colón"),
    ("El Malo", "Willie Colón"),
    ("Buscando Guayaba", "Héctor Lavoe"),
    ("Periódico de Ayer", "Héctor Lavoe"),
    ("Hacha y Machete", "Héctor Lavoe"),
    ("Timbalero", "Héctor Lavoe"),
    ("Comedia", "Héctor Lavoe"),

    # ── RUBÉN BLADES ────────────────────────────────────────────────────────
    ("Pedro Navaja", "Rubén Blades"),
    ("Plástico", "Rubén Blades Willie Colón"),
    ("Siembra", "Rubén Blades Willie Colón"),
    ("Amor y Control", "Rubén Blades"),
    ("El Padre Antonio y el Monaguillo Andrés", "Rubén Blades"),
    ("Decisiones", "Rubén Blades"),
    ("Buscando América", "Rubén Blades"),
    ("Palo Pa Rumba", "Rubén Blades"),

    # ── TITO PUENTE ─────────────────────────────────────────────────────────
    ("Oye Como Va", "Tito Puente"),
    ("Para Los Rumberos", "Tito Puente"),
    ("Ran Kan Kan", "Tito Puente"),
    ("El Rey del Timbal", "Tito Puente"),
    ("Mambo Diablo", "Tito Puente"),
    ("Babarabatiri", "Tito Puente"),

    # ── MARC ANTHONY ────────────────────────────────────────────────────────
    ("Vivir Mi Vida", "Marc Anthony"),
    ("Valió la Pena", "Marc Anthony"),
    ("Que Precio Tiene el Cielo", "Marc Anthony"),
    ("Tu Amor Me Hace Bien", "Marc Anthony"),
    ("Flor Pálida", "Marc Anthony"),
    ("Nadie Como Ella", "Marc Anthony"),
    ("Ahora Quien", "Marc Anthony"),
    ("Y Hubo Alguien", "Marc Anthony"),
    ("Contra la Corriente", "Marc Anthony"),
    ("Si Te Vas", "Marc Anthony"),
    ("Vivir Lo Nuestro", "Marc Anthony La India"),

    # ── OSCAR D'LEÓN ────────────────────────────────────────────────────────
    ("Llorarás", "Oscar D'León"),
    ("Salserin", "Oscar D'León"),
    ("El Pedregal", "Oscar D'León"),
    ("La Salsa Llego", "Oscar D'León"),
    ("Detalles", "Oscar D'León"),
    ("Peso Sobre Peso", "Oscar D'León"),

    # ── GILBERTO SANTA ROSA ─────────────────────────────────────────────────
    ("Que Manera de Quererte", "Gilberto Santa Rosa"),
    ("Perdoname", "Gilberto Santa Rosa"),
    ("Vivir Sin Ella", "Gilberto Santa Rosa"),
    ("Conciencia", "Gilberto Santa Rosa"),
    ("Conteo Regresivo", "Gilberto Santa Rosa"),
    ("Una Fantasia", "Gilberto Santa Rosa"),

    # ── FANIA ALL STARS ─────────────────────────────────────────────────────
    ("Quítate Tú Pa Ponerme Yo", "Fania All Stars"),
    ("Canto a Borinquen", "Fania All Stars"),
    ("Descarga Fania", "Fania All Stars"),
    ("Congo Bongo", "Fania All Stars"),
    ("Barretto Power", "Ray Barretto"),
    ("Indestructible", "Ray Barretto"),

    # ── JOHNNY PACHECO & CHEO FELICIANO ─────────────────────────────────────
    ("Anacaona", "Johnny Pacheco Celia Cruz"),
    ("Quítate La Máscara", "Cheo Feliciano"),
    ("Sally", "Cheo Feliciano"),
    ("El Ratón", "Cheo Feliciano"),
    ("Amada Mia", "Cheo Feliciano"),

    # ── LA INDIA ────────────────────────────────────────────────────────────
    ("Nunca Voy a Olvidarte", "La India"),
    ("Ese Hombre", "La India"),
    ("Llora", "La India"),
    ("Seré Tuya", "La India"),

    # ── EL GRAN COMBO DE PUERTO RICO ────────────────────────────────────────
    ("No Hay Cama Pa Tanta Gente", "El Gran Combo de Puerto Rico"),
    ("Un Verano en Nueva York", "El Gran Combo de Puerto Rico"),
    ("Brindemos", "El Gran Combo de Puerto Rico"),
    ("Ojos Chinos", "El Gran Combo de Puerto Rico"),
    ("Me Liberé", "El Gran Combo de Puerto Rico"),

    # ── SONORA PONCEÑA ──────────────────────────────────────────────────────
    ("El Malo del Cuento", "Sonora Ponceña"),
    ("Fuego a la Jicotea", "Sonora Ponceña"),
    ("Tú y Yo", "Sonora Ponceña"),

    # ── CUBA: LOS VAN VAN ───────────────────────────────────────────────────
    ("Sandunguera", "Los Van Van"),
    ("Soy Todo", "Los Van Van"),
    ("El Negro Está Cocinando", "Los Van Van"),
    ("Aquí el que Baila Gana", "Los Van Van"),
    ("La Habana No Aguanta Más", "Los Van Van"),
    ("Te Pone la Cabeza Mala", "Los Van Van"),
    ("Llegó Van Van", "Los Van Van"),

    # ── CUBA: NG LA BANDA ───────────────────────────────────────────────────
    ("La Expresiva", "NG La Banda"),
    ("Santa Palabra", "NG La Banda"),
    ("El Trágico", "NG La Banda"),
    ("Echale Limón", "NG La Banda"),

    # ── CUBA: ISSAC DELGADO ─────────────────────────────────────────────────
    ("Que Tú Quieres Que Te Diga", "Issac Delgado"),
    ("No Me Mires a los Ojos", "Issac Delgado"),
    ("La Curiosidad", "Issac Delgado"),

    # ── CUBA: CHARANGA HABANERA ─────────────────────────────────────────────
    ("El Temba", "Charanga Habanera"),
    ("La Intervención", "Charanga Habanera"),
    ("Pa Que Se Entere La Habana", "Charanga Habanera"),

    # ── CUBA: BENNY MORÉ ────────────────────────────────────────────────────
    ("Bonito y Sabroso", "Benny Moré"),
    ("Qué Bueno Baila Usted", "Benny Moré"),
    ("Maracaibo Oriental", "Benny Moré"),
    ("Santa Isabel de las Lajas", "Benny Moré"),
    ("Hoy Como Ayer", "Benny Moré"),

    # ── CUBA: ARSENIO RODRÍGUEZ ─────────────────────────────────────────────
    ("Fuego en el 23", "Arsenio Rodríguez"),
    ("Bruca Maniguá", "Arsenio Rodríguez"),

    # ── CUBA: SONORA MATANCERA ──────────────────────────────────────────────
    ("El Yerbero Moderno", "Celia Cruz Sonora Matancera"),
    ("Cao Cao Mani Picao", "Sonora Matancera"),
    ("Burundanga", "Celia Cruz Sonora Matancera"),

    # ── CUATRO CARGY / CUARTETO PATRIA ──────────────────────────────────────
    ("Chan Chan", "Cuatro Cargy"),
    ("De Camino a la Vereda", "Cuatro Cargy"),
    ("El Cuarto de Tula", "Cuatro Cargy"),
    ("Lágrimas Negras", "Cuarteto Patria"),

    # ── BUENA VISTA SOCIAL CLUB ─────────────────────────────────────────────
    ("Chan Chan", "Buena Vista Social Club"),
    ("Dos Gardenias", "Ibrahim Ferrer Buena Vista Social Club"),
    ("Y Tú Qué Has Hecho", "Buena Vista Social Club"),
    ("Quizás Quizás Quizás", "Compay Segundo"),
    ("Veinte Años", "Omara Portuondo Buena Vista Social Club"),
    ("El Cuarto de Tula", "Buena Vista Social Club"),
    ("Candela", "Buena Vista Social Club"),

    # ── VICTOR MANUELLE ─────────────────────────────────────────────────────
    ("Tengo Ganas", "Víctor Manuelle"),
    ("Un Amor Como el Nuestro", "Víctor Manuelle"),
    ("Ironías", "Víctor Manuelle La India"),
    ("Por Ella", "Víctor Manuelle"),
    ("Que Pena Me Das", "Víctor Manuelle"),

    # ── GRUPO NICHE ─────────────────────────────────────────────────────────
    ("Cali Pachanguero", "Grupo Niche"),
    ("Una Aventura", "Grupo Niche"),
    ("Buenaventura y Caney", "Grupo Niche"),
    ("A Prueba de Fuego", "Grupo Niche"),
    ("Querer es Poder", "Grupo Niche"),
    ("Etnia", "Grupo Niche"),

    # ── GUAYACÁN ORQUESTA ───────────────────────────────────────────────────
    ("Oiga Mire Vea", "Guayacán Orquesta"),
    ("Cada Vez Que Pienso en Ti", "Guayacán Orquesta"),

    # ── JOE ARROYO ──────────────────────────────────────────────────────────
    ("La Rebelión", "Joe Arroyo"),
    ("A Mi Dios Todo le Debo", "Joe Arroyo"),
    ("En Barranquilla Me Quedo", "Joe Arroyo"),
    ("Yamulemao", "Joe Arroyo"),

    # ── ROBERTO ROENA ───────────────────────────────────────────────────────
    ("El Progreso", "Roberto Roena"),
    ("Mi Desengaño", "Roberto Roena"),

    # ── EDDIE SANTIAGO & SALSA ROMÁNTICA ────────────────────────────────────
    ("Desnúdate Mujer", "Eddie Santiago"),
    ("Tú Me Quemas", "Eddie Santiago"),
    ("Antología", "Wilfrido Vargas"),
    ("Abusadora", "Wilfrido Vargas"),

    # ── EDDIE PALMIERI ───────────────────────────────────────────────────────
    ("Mucho Corazón", "Eddie Palmieri"),
    ("Vámonos Pa'l Monte", "Eddie Palmieri"),
    ("La Perfecta", "Eddie Palmieri"),

    # ── PÉREZ PRADO ─────────────────────────────────────────────────────────
    ("Mambo No 5", "Pérez Prado"),
    ("Qué Rico el Mambo", "Pérez Prado"),
    ("Guaglione", "Pérez Prado"),

    # ── WILLIE CHIRINO ───────────────────────────────────────────────────────
    ("Nuestro Día Ya Viene Llegando", "Willie Chirino"),
    ("Soy", "Willie Chirino"),
]

# De-duplicate while preserving order
_seen: set = set()
SALSA_SONGS_UNIQUE = []
for _item in SALSA_SONGS:
    _key = (_item[0].lower(), _item[1].lower())
    if _key not in _seen:
        _seen.add(_key)
        SALSA_SONGS_UNIQUE.append(_item)


# ---------------------------------------------------------------------------
# Authentication
# ---------------------------------------------------------------------------

def get_authenticated_service():
    """Return an authenticated YouTube API client."""
    creds = None

    if os.path.exists(TOKEN_FILE):
        creds = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists(CLIENT_SECRETS_FILE):
                sys.exit(
                    f"\n[ERROR] '{CLIENT_SECRETS_FILE}' not found.\n"
                    "Download your OAuth 2.0 credentials from:\n"
                    "https://console.cloud.google.com/\n"
                    f"and save them as '{CLIENT_SECRETS_FILE}' here.\n"
                )
            flow = google_auth_oauthlib.flow.InstalledAppFlow.from_client_secrets_file(
                CLIENT_SECRETS_FILE, SCOPES
            )
            creds = flow.run_local_server(port=0)

        with open(TOKEN_FILE, "w") as f:
            f.write(creds.to_json())

    return googleapiclient.discovery.build(
        API_SERVICE_NAME, API_VERSION, credentials=creds
    )


# ---------------------------------------------------------------------------
# YouTube helpers
# ---------------------------------------------------------------------------

def create_playlist(youtube, title: str, description: str, privacy: str) -> str:
    """Create a YouTube playlist and return its ID."""
    response = youtube.playlists().insert(
        part="snippet,status",
        body={
            "snippet": {"title": title, "description": description, "defaultLanguage": "es"},
            "status": {"privacyStatus": privacy},
        },
    ).execute()
    pid = response["id"]
    print(f"\nPlaylist created: https://www.youtube.com/playlist?list={pid}")
    return pid


def search_video(youtube, query: str):
    """Return the top YouTube video ID for *query*, or None."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            resp = youtube.search().list(
                part="id,snippet",
                q=query,
                type="video",
                videoCategoryId="10",
                maxResults=1,
            ).execute()
            items = resp.get("items", [])
            return items[0]["id"]["videoId"] if items else None
        except googleapiclient.errors.HttpError as exc:
            if exc.resp.status in (403, 429):
                wait = RETRY_DELAY * attempt
                print(f" [quota] waiting {wait}s …", end="", flush=True)
                time.sleep(wait)
            else:
                raise
    return None


def add_to_playlist(youtube, playlist_id: str, video_id: str) -> bool:
    """Add *video_id* to *playlist_id*. Returns True on success."""
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            youtube.playlistItems().insert(
                part="snippet",
                body={
                    "snippet": {
                        "playlistId": playlist_id,
                        "resourceId": {"kind": "youtube#video", "videoId": video_id},
                    }
                },
            ).execute()
            return True
        except googleapiclient.errors.HttpError as exc:
            if exc.resp.status == 409:
                return True  # already in playlist
            if exc.resp.status in (403, 429):
                wait = RETRY_DELAY * attempt
                print(f" [quota] waiting {wait}s …", end="", flush=True)
                time.sleep(wait)
            else:
                raise
    return False


# ---------------------------------------------------------------------------
# Progress persistence (resume after quota reset)
# ---------------------------------------------------------------------------

PROGRESS_FILE = "salsa_playlist_progress.json"


def load_progress() -> dict:
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE) as f:
            return json.load(f)
    return {"playlist_id": None, "added": []}


def save_progress(state: dict):
    with open(PROGRESS_FILE, "w") as f:
        json.dump(state, f, indent=2)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    youtube = get_authenticated_service()
    state = load_progress()

    if not state["playlist_id"]:
        pid = create_playlist(youtube, PLAYLIST_TITLE, PLAYLIST_DESCRIPTION, PLAYLIST_PRIVACY)
        state["playlist_id"] = pid
        save_progress(state)
    else:
        pid = state["playlist_id"]
        print(f"\nResuming playlist: https://www.youtube.com/playlist?list={pid}")

    added_keys = set(state["added"])
    added_count = len(added_keys)
    failed = []
    total = len(SALSA_SONGS_UNIQUE)

    print(f"\nProcessing {total} songs...\n")

    for idx, (title, artist) in enumerate(SALSA_SONGS_UNIQUE, start=1):
        key = f"{title}|{artist}"
        if key in added_keys:
            print(f"[{idx:3}/{total}] Already added: {title} — {artist}")
            continue

        query = f"{title} {artist} salsa"
        print(f"[{idx:3}/{total}] Searching: {query!r}", end="", flush=True)

        video_id = search_video(youtube, query)
        if not video_id:
            print(" -> Not found")
            failed.append((title, artist))
            continue

        ok = add_to_playlist(youtube, pid, video_id)
        if ok:
            print(f" -> Added (youtu.be/{video_id})")
            added_count += 1
            state["added"].append(key)
            save_progress(state)
        else:
            print(" -> Failed to add")
            failed.append((title, artist))

        time.sleep(0.3)  # polite delay

    print(f"\n{'─'*60}")
    print(f"Done! {added_count} songs added.")
    print(f"Playlist: https://www.youtube.com/playlist?list={pid}")
    if failed:
        print(f"\n{len(failed)} songs not found/added:")
        for t, a in failed:
            print(f"  • {t} — {a}")
    print(
        "\nTip: If the daily quota was exceeded, re-run tomorrow.\n"
        "Progress is saved in 'salsa_playlist_progress.json'.\n"
    )


if __name__ == "__main__":
    main()
