import json
import os
import time
import requests

class BackupCats:
    BASE_URL = 'https://cataas.com/cat'
    GROUP_NAME = 'PD-158'

    def __init__(self, token):
        self.token = token

    def _make_url(self, text):
        if text.strip() != '':
            return f'{self.BASE_URL}/says/{text}'
        else:
            return self.BASE_URL

    def _get_cat_info(self, text, size):
        report = [{'file_name': f'{text}.jpg',
                   'size': size
        }]
        with open('report.json', 'w') as file:
            json.dump(report, file, indent=4, ensure_ascii=False)
            print(f'данные по картинке сохранены в файл: report.json')

    def _create_folder(self):
        params = {'path': f'/{self.GROUP_NAME}'}
        headers = {'Authorization': self.token}
        response = requests.put('https://cloud-api.yandex.net/v1/disk/resources', params=params, headers=headers)
        return response.status_code

    def _get_photo_data(self, text):
        response = requests.get(self._make_url(text))
        print(f'полученил данные картинки, код ответа: {response.status_code}')
        self._get_cat_info(text, len(response.content))
        data = response.content
        return data

    def _create_upload_url(self, text):
        params = {'path': f'/{self.GROUP_NAME}/{text}', 'overwrite': 'true'}
        headers = {'Authorization' : f'OAuth {self.token}'}
        response = requests.get('https://cloud-api.yandex.net/v1/disk/resources/upload', params=params, headers=headers)
        return response.json()['href']

    def load_to_YDisk(self, text):
        data = self._get_photo_data(text)
        print(f'создал папку на яндекс диске, код ответа: {self._create_folder()}')
        upload_url = self._create_upload_url(text)
        response = requests.put(upload_url, data=data)
        if response.status_code != 201:
            print(f'ошибка при загрузке файла на яндекс диск, код ответа: {response.status_code}')
        else:
            print(f'файл успешно загружен на яндекс диск, код ответа: {response.status_code}')

if __name__ == '__main__':
    text = input('Введите текст для картинки: ')
    token = input('Введите токен Яндекс Диска: ')
    cat_saver = BackupCats(token)
    cat_saver.load_to_YDisk(text)
