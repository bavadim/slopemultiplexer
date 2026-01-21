# Telegram Channel Parser

Парсер последних сообщений из телеграм‑каналов для последующего анализа. Использует Telethon.

## Установка

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Настройка

Нужны `api_id` и `api_hash` от [my.telegram.org](https://my.telegram.org).

Создайте файл `.env_test`, скопировав `env_example`, и заполните значения.

```bash
cp env_example .env_test
```

```bash
export TELEGRAM_API_ID=123456
export TELEGRAM_API_HASH="0123456789abcdef0123456789abcdef"
```

При первом запуске Telethon попросит номер телефона и код подтверждения — сессия сохранится в файле `slope.session`.

## Запуск

```bash
set -a
source .env_test
set +a
python parse.py <channel> --limit <count>
```

Примеры:

```bash
python parse.py @telegram --limit 10
python parse.py telegram --limit 10
```

Вывод — JSON Lines (одна строка = одно сообщение), в Unicode без `\\uXXXX`.
Сообщения без текста пропускаются.

```json
{"id": 123, "date": "2024-01-01T12:00:00+00:00", "sender_id": 777000, "text": "...", "views": 1000, "forwards": 5, "replies": 2}
```

## Структура

- `parse.py` — основной скрипт
- `requirements.txt` — зависимости
- `TEST_Plan.md` — план ручного тестирования
