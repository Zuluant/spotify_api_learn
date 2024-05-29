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


def get_id_from_url(url):
    pattern = '\/(\d.*)\?'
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


def information_about_track_by_id(token, url):

    track_id = get_id_from_url(url)

    if track_id.get('id') is None:
        return 'invalid url'

    url_with_id = f'https://api.spotify.com/v1/tracks/{track_id.get("id")}'
    headers = get_auth_header(token)
    response = get(url_with_id, headers=headers)
    json_response = json.loads(response.content)

    return json_response


if __name__ == "__main__":

    legit_url = 'https://open.spotify.com/track/2Gt7fjNlx901pPRkvBiNBZ?si=e405b28716314761'

    token = get_token()
    print(information_about_track_by_id(token, legit_url))

    # result = search_for_artist(token, 'Пошлая Молли')
    # print(result.get('name'))
    # artist_id = result.get('id')
    # songs = get_songs_by_artist(token, artist_id)
    # for idx, song in enumerate(songs):
    #     print(f'{idx + 1}. {song.get("name")}')
