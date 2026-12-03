# Spotify → YouTube Music

Скрипт приймає посилання на трек у Spotify і знаходить той самий трек на YouTube Music. Навчальний проєкт для роботи з двома зовнішніми API.

## Як працює

1. Із посилання Spotify витягується ID треку.
2. Скрипт отримує токен Spotify (OAuth 2.0, Client Credentials) і через Spotify Web API бере назву треку та виконавця.
3. За назвою та виконавцем шукає відео через YouTube Data API v3.
4. Повертає посилання на YouTube Music.

## Технології

- **Python**, **requests**
- **Spotify Web API** (авторизація, пошук, інформація про треки)
- **YouTube Data API v3** (`google-api-python-client`)
- регулярні вирази для розбору посилань

## Запуск

```bash
pip install requests google-api-python-client
export CLIENT_ID_SPOTIFY_API="..."
export CLIENT_SECRET_SPOTIFY_API="..."
export YOUTUBE_API_KEY="..."
python main.py
```
