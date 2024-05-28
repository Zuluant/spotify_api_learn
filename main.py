import json
import os
import base64
from requests import post, get
import re

CLIENT_ID = os.environ.get('CLIENT_ID_SPOTIFY_API')
CLIENT_SECRET = os.environ.get('CLIENT_SECRET_SPOTIFY_API')

def get_token():
    auth_string = f'{CLIENT_ID}:{CLIENT_SECRET}'
    auth_bytes = auth_string.encode('utf-8')
    auth_base64 = str(base64.b64encode(auth_bytes), 'utf-8')

    url = 'https://accounts.spotify.com/api/token'
    headers = {
        'Authorization': f'Basic {auth_base64}',
        'Content-Type': 'application/x-www-form-urlencoded'
    }
    data = {'grant_type': 'client_credentials'}
    result = post(url, headers=headers, data=data)
    json_result = json.loads(result.content)
    token = json_result['access_token']
    return token


def get_auth_header(token):
    return {'Authorization': f'Bearer {token}'}

def search_for_artist(token, artist_name):
    url = 'https://api.spotify.com/v1/search'
    headers = get_auth_header(token)
    query = f'?q={artist_name}&type=artist&limit=1'

    query_url = f'{url}{query}'
    result = get(query_url, headers=headers)
    json_result = json.loads(result.content)['artists']['items']
    if len(json_result) == 0:
        print('No artist with this name exists...')
        return None

    return json_result[0]

def get_songs_by_artist(token, artist_id):
    url = f'https://api.spotify.com/v1/artists/{artist_id}/top-tracks?country=US'
    headers = get_auth_header(token)
    result = get(url, headers=headers)
    json_result = json.loads(result.content)['tracks']
    return json_result


def search_for_track_information(token, track_name):
    query_url = f'https://api.spotify.com/v1/search?q={track_name}&type=track&limit=1'
    search_result = get(query_url, headers=get_auth_header(token))
    json_search_result = json.loads(search_result.content)['tracks']
    track_id = json_search_result['items'][-1].get('id')
    url_with_id = f'https://api.spotify.com/v1/tracks/{track_id}'
    result_search_track_by_id = get(url_with_id, headers=get_auth_header(token))
    json_result = json.loads(result_search_track_by_id.content)
    result = [f'name of the track: {json_result.get("name")}', f'artists: {json_result.get("artists")[0].get("name")}', f'album: {"single" if json_result.get("album").get("album_type") == "single" else json_result.get("album").get("name")}', f'popularity: {json_result.get("popularity")}']
    return '\n'.join(result)


def get_id_from_link(link):
    result = {'id': re.search('\/(\d.*)\?', link).group(1)}
    return result


print(get_id_from_link('https://open.spotify.com/track/2Gt7fjNlx901pPRkvBiNBZ?si=e405b28716314761'))


token = get_token()
# a = search_for_track_information(token, 'ванька встанька 2')
# print(a)

# result = search_for_artist(token, 'Пошлая Молли')
# print(result.get('name'))

# artist_id = result.get('id')
# songs = get_songs_by_artist(token, artist_id)
#
# for idx, song in enumerate(songs):
#     print(f'{idx + 1}. {song.get("name")}')
