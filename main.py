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

    def _download_cat(self, text, data):
        path = f'{os.getcwd()}'
        with open(f'{path}/{text}.json', 'w') as file:
                json.dump(data, file, indent=4, ensure_ascii=False)
                print(f'данные по картинке сохранены в файл: {path}/{text}.json')

    def _create_folder(self):
        params = {'path': f'/{self.GROUP_NAME}'}
        headers = {'Authorization': token}
        response = requests.put('https://cloud-api.yandex.net/v1/disk/resources', params=params, headers=headers)
        return response.status_code

    def _check_load(self, response, headers):
        status = requests.get(response.json()['href'], headers=headers)
        while status.json()['status'] == 'in-progress':
            print('загружаю, ожидайте')
            time.sleep(1)
            status = requests.get(response.json()['href'], headers=headers)
        match status.json()['status']:
            case 'failed':
                print('операцию совершить не удалось, попробуйте повторить изначальный запрос копирования, перемещения или удаления')
            case 'success':
                print('операция успешно завершена')
            case _:
                print('неизвестная ошибка, файл не загружен')

    def get_photo_data(self, text):
        params = {'json': True}
        response = requests.get(self._make_url(text), params=params)
        print(f'полученил данные картинки, код ответа: {response.status_code}')
        self._download_cat(text, response.json())
        return response.json()

    def load_to_YDisk(self, text):
        self.get_photo_data(text)
        print(f'создал папку на яндекс диске, код ответа: {self._create_folder()}')
        params = {'url': self._make_url(text), 'path': f'/{self.GROUP_NAME}/{text}'}
        headers = {'Authorization' : token}
        response = requests.post('https://cloud-api.yandex.net/v1/disk/resources/upload', params=params, headers=headers)
        self._check_load(response, headers)


if __name__ == '__main__':
    text = input('Введите текст для картинки: ')
    token = input('Введите токен Яндекс Диска: ')
    cat_saver = BackupCats(token)
    cat_saver.load_to_YDisk(text)
