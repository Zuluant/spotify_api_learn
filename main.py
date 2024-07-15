import json
import os
import base64
import requests
import re
import telebot
from ytmusicapi import YTMusic

from googleapiclient.discovery import build

SPOTIFY_CLIENT_ID = os.environ.get('CLIENT_ID_SPOTIFY_API')
SPOTIFY_CLIENT_SECRET = os.environ.get('CLIENT_SECRET_SPOTIFY_API')
YOUTUBE_API_KEY = os.environ.get('YOUTUBE_API_KEY')
YOUTUBE_API_SERVICE_NAME = 'youtube'
YOUTUBE_API_VERSION = 'v3'
BOT_TOKEN = os.environ.get('MUSIC_URL_CONVERTER_BOT')

def get_token_spotify():
    auth_string = f'{SPOTIFY_CLIENT_ID}:{SPOTIFY_CLIENT_SECRET}'
    auth_bytes = auth_string.encode('utf-8')
    auth_base64 = str(base64.b64encode(auth_bytes), 'utf-8')

    url = 'https://accounts.spotify.com/api/token'
    headers = {
        'Authorization': f'Basic {auth_base64}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    data = {'grant_type': 'client_credentials'}
    result = requests.post(url, headers=headers, data=data)
    json_result = json.loads(result.content)
    token = json_result['access_token']
    return token


def get_auth_header_spotify(token):
    return {'Authorization': f'Bearer {token}'}

def search_for_artist_spotify(token, artist_name):
    url = 'https://api.spotify.com/v1/search'
    headers = get_auth_header_spotify(token)
    query = f'?q={artist_name}&type=artist&limit=1'

    query_url = f'{url}{query}'
    result = requests.get(query_url, headers=headers)
    json_result = json.loads(result.content)['artists']['items']
    if len(json_result) == 0:
        print('No artist with this name exists...')
        return None

    return json_result[0]

def get_songs_by_artist_spotify(token, artist_id):
    url = f'https://api.spotify.com/v1/artists/{artist_id}/top-tracks?country=US'
    headers = get_auth_header_spotify(token)
    result = requests.get(url, headers=headers)
    json_result = json.loads(result.content)['tracks']
    return json_result


def get_id_from_url_spotify(url):
    if '?si=' in url:
        pattern = r'\/(\d.*)\?'
    else:
        pattern = r'\/(\d.*)'
    re_pattern_id = re.search(pattern, url)
    if re_pattern_id:
        id_from_url = re_pattern_id.group(1)
    else:
        id_from_url = None
        print('invalid url')
    result = {
        'id': id_from_url
    }
    return result


def get_track_info_spotify(token, track_id):
    url = f'https://api.spotify.com/v1/tracks/{track_id}'
    headers = get_auth_header_spotify(token)
    response = requests.get(url, headers=headers)

    json_response = json.loads(response.content)

    track_name = json_response.get('name')

    artists_from_json_response = json_response.get('artists')
    artists_list_unpacking = artists_from_json_response[0]
    artist_name = artists_list_unpacking.get('name')

    external_urls = json_response.get('external_urls')
    spotify_track_url = external_urls.get('spotify')

    external_ids = json_response.get('external_ids')
    isrc = external_ids.get('isrc')

    result = {
        'track_name': track_name,
        'artist_name': artist_name,
        'spotify_track_url': spotify_track_url,
        'isrc': isrc
    }

    return result


def get_spotify_url_by_track_name(token, track_name, artist_name):

    headers = get_auth_header_spotify(token)

    lower_case_track_name = track_name.lower()
    lower_case_artist_name = artist_name.lower()
    remove_topic_from_artist_name = lower_case_artist_name.replace("- topic", "")

    url = f'https://api.spotify.com/v1/search'
    query = f'?q={lower_case_track_name} {remove_topic_from_artist_name}&type=track'
    query_url = f'{url}{query}'

    response = requests.get(query_url, headers=headers)
    json_response = json.loads(response.content)

    tracks = json_response.get('tracks')
    items = tracks.get('items')

    unpacked_items = items[0]

    external_urls = unpacked_items.get('external_urls')
    track_url = external_urls.get('spotify')

    return track_url


def get_service_youtube():
    service = build(YOUTUBE_API_SERVICE_NAME, YOUTUBE_API_VERSION, developerKey=YOUTUBE_API_KEY)
    return service


def get_info_from_yt_video(video_name, artist_name):
    req_search = get_service_youtube().search()
    req_list = req_search.list(q=f'{video_name} {artist_name}', part='snippet', type='video', maxResults=1)
    req_execute = req_list.execute()
    item = req_execute.get('items')
    unpacked_item = item[0]
    ids = unpacked_item.get('id')
    video_id = ids.get('videoId')
    result = {
        'video_id': video_id
    }
    return result


def get_yt_music_url(video_id):
    result = f'https://music.youtube.com/watch?v={video_id}'
    return result


def get_id_from_url_yt_music(url):
    if '&si=' in url:
        pattern = r'/watch\?v=(\w*.*)&si'
    else:
        pattern = r'/watch\?v=(\w*.*)'
    re_pattern_id = re.search(pattern, url)
    if re_pattern_id:
        id_from_url = re_pattern_id.group(1)
    else:
        id_from_url = None
        print('invalid url')
    result = {
        'id': id_from_url
    }

    return result


def get_yt_video_info_by_id(id):
    yt_request_url = f'https://www.googleapis.com/youtube/v3/videos?part=id%2C+snippet&id={id}&key={YOUTUBE_API_KEY}'
    req = requests.get(yt_request_url)

    json_response = json.loads(req.content)
    items = json_response.get('items')
    unpacked_items = items[0]
    snippet = unpacked_items.get('snippet')
    title = snippet.get('title')
    channel_title = snippet.get('channelTitle')

    video_name = title
    channel_name = channel_title

    result = {
        'video_name': video_name,
        'channel_name': channel_name
    }

    return result


def search_track_on_yt_music(track_name, artist_name):
    ytmusic = YTMusic()
    search_result = ytmusic.search(f'{artist_name} {track_name}', filter='songs')

    top_track = search_result[0]
    video_id = top_track.get('videoId')

    result_yt_music_url = f'https://music.youtube.com/watch?v={video_id}'

    return result_yt_music_url


def get_info_from_yt_music_video(video_id):
    ytmusic = YTMusic()
    search_song_by_id = ytmusic.get_song(video_id)
    song_video_details = search_song_by_id.get('videoDetails')

    title = song_video_details.get('title')
    author = song_video_details.get('author')

    result = {
        'track_name': title,
        'artist_name': author
    }

    return result




def main_function(url):
    if 'open.spotify.com' in url:

        track_data_spotify = get_id_from_url_spotify(url)
        track_id_spotify = track_data_spotify.get('id')
        token_spotify = get_token_spotify()
        track_info_spotify = get_track_info_spotify(token_spotify, track_id_spotify)

        track_name = track_info_spotify.get('track_name')
        artist_name = track_info_spotify.get('artist_name')

        result = search_track_on_yt_music(track_name, artist_name)

    else:
        video_id = get_id_from_url_yt_music(url).get('id')

        yt_music_video_info = get_info_from_yt_music_video(video_id)
        video_name = yt_music_video_info.get('track_name')
        channel_name = yt_music_video_info.get('artist_name')

        token_spotify = get_token_spotify()

        spotify_track_url = get_spotify_url_by_track_name(token_spotify, video_name, channel_name)
        result = f'spotify link: \n{spotify_track_url}'

    return result


if __name__ == "__main__":

    # url = 'https://open.spotify.com/track/0wEGo9LsSrSUz9HOtraWAO?si=6a4828abec7a4276'
    # url_edit = 'https://open.spotify.com/track/7kcApwUclbIw9B6MuVmqPc?si=4cbb8402ad194a51'
    # new_url = 'https://open.spotify.com/track/3mtD9289UiIcGWu6BOvS1t?si=61384377674c44b3'

    # print(main_function(url))
    # print(main_function(url_edit))
    # print(main_function(new_url))

    bot = telebot.TeleBot(BOT_TOKEN)

    @bot.message_handler(commands=['start'])
    def main(message):
        bot.send_message(message.chat.id, 'insert track link:')


    @bot.message_handler()
    def url_converter(message):
        if 'open.spotify.com' in message.text or 'music.youtube.com' in message.text:
            bot.send_message(message.chat.id, main_function(message.text))
        else:
            bot.send_message(message.chat.id, 'incorrect url')

    bot.polling(none_stop=True)
