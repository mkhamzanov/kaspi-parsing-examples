"""
Утилиты для парсинга категорий Kaspi.kz

Содержит:
- Заголовки запросов (имитация браузера)
- Функции для работы с деревом категорий
- Вспомогательные функции
"""

import requests
import urllib3
from datetime import datetime

# Отключаем предупреждения о SSL (Kaspi использует свой сертификат)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# ─── Настройки ───────────────────────────────────────────────

# ID города (750000000 = Алматы). Можно менять на свой город.
# Примеры: Астана = 710000000, Шымкент = 790000000
CITY_ID = '750000000'

# Заголовки — имитируем обычный браузер.
# Без них сервер может вернуть 403.
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/120.0.0.0 Safari/537.36'
    ),
    'Accept': 'application/json, text/plain, */*',
    'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7',
    'Referer': 'https://kaspi.kz/',
}


# ─── Функции ─────────────────────────────────────────────────

def get_timestamp():
    """Возвращает текущее время в формате YYYY-MM-DD HH:MM:SS"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')


def print_info():
    """Выводит информацию о текущих настройках"""
    print('=' * 50)
    print('  Kaspi.kz Category Parser')
    print('=' * 50)
    print(f'  Город (CITY_ID): {CITY_ID}')
    print(f'  Время запуска:   {get_timestamp()}')
    print('=' * 50)


def get_category_tree(category_code):
    """
    Получает дерево подкатегорий для заданной основной категории.

    Args:
        category_code: код категории (например, 'Smartphones')

    Returns:
        dict с ключом 'items' — список подкатегорий
    """
    url = 'https://kaspi.kz/yml/product-view/pl/filters'
    params = {
        'q': f':category:{category_code}:availableInZones:Magnum_ZONE1',
        'text': '',
        'all': 'false',
        'sort': 'relevance',
        'ui': 'd',
        'i': '-1',
        'c': CITY_ID,
    }

    response = requests.get(
        url, params=params, headers=HEADERS,
        verify=False, timeout=15
    )
    response.raise_for_status()

    data = response.json()
    tree = data.get('data', {}).get('treeCategory', {})
    return tree


def flatten_categories(items, main_code, main_title, parent_id=None, parent_title=None, level=0):
    """
    Рекурсивно разворачивает дерево категорий в плоский список.

    Args:
        items: список элементов дерева
        main_code: код основной (корневой) категории
        main_title: название основной категории
        parent_id: ID родительской категории
        parent_title: название родительской категории
        level: текущий уровень вложенности

    Returns:
        list[dict] — плоский список категорий
    """
    rows = []

    for item in items:
        row = {
            'main_category_code': main_code,
            'main_category_title': main_title,
            'id': item.get('id', ''),
            'title': item.get('title', ''),
            'title_ru': item.get('titleRu', ''),
            'link': item.get('link', ''),
            'active': item.get('active', False),
            'count': item.get('count', 0),
            'popularity': item.get('popularity', 0),
            'expanded': item.get('expanded', False),
            'parent_id': parent_id or '',
            'parent_title': parent_title or '',
            'level': level,
        }
        rows.append(row)

        # Рекурсия: если есть вложенные items — спускаемся глубже
        if item.get('items'):
            child_rows = flatten_categories(
                item['items'], main_code, main_title,
                parent_id=item.get('id', ''),
                parent_title=item.get('title', ''),
                level=level + 1
            )
            rows.extend(child_rows)

    return rows
