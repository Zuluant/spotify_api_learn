import json
import os
import base64
import requests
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
    result = requests.post(url, headers=headers, data=data)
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
    result = requests.get(query_url, headers=headers)
    json_result = json.loads(result.content)['artists']['items']
    if len(json_result) == 0:
        print('No artist with this name exists...')
        return None

    return json_result[0]

def get_songs_by_artist(token, artist_id):
    url = f'https://api.spotify.com/v1/artists/{artist_id}/top-tracks?country=US'
    headers = get_auth_header(token)
    result = requests.get(url, headers=headers)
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


def get_track_info(token, track_id):
    url = f'https://api.spotify.com/v1/tracks/{track_id}'
    headers = get_auth_header(token)
    response = requests.get(url, headers=headers)

    json_response = json.loads(response.content)

    track_name = json_response.get('name')

    artists_from_json_response = json_response.get('artists')
    artists_list_unpacking = artists_from_json_response[0]
    artist_name = artists_list_unpacking.get('name')

    dict_track_url = json_response.get('external_urls')
    spotify_track_url = dict_track_url.get('spotify')

    external_ids = json_response.get('external_ids')
    isrc = external_ids.get('isrc')

    result = {
        'track_name': track_name,
        'artist_name': artist_name,
        'spotify_track_url': spotify_track_url,
        'isrc': isrc
    }

    return result


if __name__ == "__main__":

    legit_url = 'https://open.spotify.com/track/2Gt7fjNlx901pPRkvBiNBZ?si=e405b28716314761'
    track_data = get_id_from_url(legit_url)
    track_id = track_data.get('id')
    token = get_token()
    print(get_track_info(token, track_id))

    # result = search_for_artist(token, 'Пошлая Молли')
    # print(result.get('name'))
    # artist_id = result.get('id')
    # songs = get_songs_by_artist(token, artist_id)
    # for idx, song in enumerate(songs):
    #     print(f'{idx + 1}. {song.get("name")}')
