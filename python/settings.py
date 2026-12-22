import json

from dir_path import SETTINGS


# Читает JSON из папки настроек независимо от места запуска игры.
def load_settings(filename):
    with open(f"{SETTINGS}/{filename}.json", encoding="utf-8") as file:
        return json.load(file)


settings = load_settings("settings")
enemy_settings = load_settings("enemy_settings")
player_settings = load_settings("player_settings")
