# TEST Plan

## Данные для тестов

Перед запуском тестов загрузите переменные окружения из `.env_test`:

```bash
set -a
source .env_test
set +a
```

Для неинтерактивного режима нужен заранее созданный файл сессии `slope.session`.
Если его нет, один раз выполните интерактивный логин (см. шаг 1 в разделе ниже),
после чего остальные проверки будут выполняться без ввода в программе.

## Эталон для сравнения (вручную)

- Откройте `TEST_CHANNEL` в Telegram Desktop.
- Запишите ID и текст последних 10 сообщений (вручную или через экспорт истории).
- Если делаете экспорт: `Chat settings -> Export chat history` и выберите JSON, затем найдите последние 10 сообщений.

## Основные функции для проверки

1. Авторизация и создание сессии
2. Парсинг канала по username (с @ и без @)
3. Ограничение количества сообщений (`--limit`)
4. Корректность формата вывода (JSON Lines)
5. Обработка несуществующего канала

## Ручная проверка

1. Авторизация и создание сессии (одноразово, интерактивно)
   - Запустить: `python parse.py "$TEST_CHANNEL" --limit 1`
   - Ввести номер телефона и код подтверждения
   - Проверить, что создался файл `slope.session`

2. Парсинг канала по username и сверка с эталоном (неинтерактивно)
   - Запустить: `python parse.py "$TEST_CHANNEL" --limit 10 > /tmp/messages_10.jsonl`
   - Запустить: `python parse.py "@$(basename "$TEST_CHANNEL")" --limit 10 > /tmp/messages_10_at.jsonl`
   - Проверить количество строк:
     `wc -l /tmp/messages_10.jsonl /tmp/messages_10_at.jsonl`
   - Сверить ID/текст с эталоном из раздела выше (Telegram Desktop/Web).

3. Проверка ограничения сообщений (неинтерактивно)
   - `--limit` считает только сообщения с непустым `text`.
   - Запустить: `python parse.py "$TEST_CHANNEL" --limit 5 > /tmp/messages_5.jsonl`
   - Убедиться, что в выводе ровно 5 строк (если в канале достаточно текстовых сообщений):
     `wc -l /tmp/messages_5.jsonl`
   - Сверить, что это последние 5 текстовых сообщений (по эталону).

4. Формат JSON Lines (неинтерактивно)
   - Запустить: `python parse.py "$TEST_CHANNEL" --limit 3 > /tmp/messages_3.jsonl`
   - Валидность JSON:
     `python - <<'PY'\nimport json\np = '/tmp/messages_3.jsonl'\nwith open(p, 'r', encoding='utf-8') as f:\n    for line in f:\n        json.loads(line)\nprint('OK')\nPY`
   - Проверка ключей:
     `python - <<'PY'\nimport json\np = '/tmp/messages_3.jsonl'\nkeys = {'id','date','sender_id','text','views','forwards','replies'}\nwith open(p, 'r', encoding='utf-8') as f:\n    for line in f:\n        obj = json.loads(line)\n        missing = keys - obj.keys()\n        if missing:\n            raise SystemExit(f'Missing keys: {missing}')\nprint('OK')\nPY`
   - Проверка, что текст не пустой:
     `python - <<'PY'\nimport json\np = '/tmp/messages_3.jsonl'\nwith open(p, 'r', encoding='utf-8') as f:\n    for line in f:\n        obj = json.loads(line)\n        if not obj.get('text'):\n            raise SystemExit('Empty text found')\nprint('OK')\nPY`
   - Проверка unicode-вывода (без \\uXXXX):
     `python - <<'PY'\nimport re\np = '/tmp/messages_3.jsonl'\nwith open(p, 'r', encoding='utf-8') as f:\n    data = f.read()\nif re.search(r'\\\\u[0-9a-fA-F]{4}', data):\n    raise SystemExit('Unicode escapes found')\nprint('OK')\nPY`
   - Проверка Markdown-ссылок (неинтерактивно):
     - Убедиться, что в последних сообщениях есть хотя бы одна ссылка с анкором.
     - Запустить: `python parse.py "$TEST_CHANNEL" --limit 20 > /tmp/messages_20.jsonl`
     - Проверить наличие шаблона `[text](https://...)`:
       `python - <<'PY'\nimport json\nimport re\np = '/tmp/messages_20.jsonl'\npattern = re.compile(r'\\[[^\\]]+\\]\\(https?://[^)]+\\)')\nwith open(p, 'r', encoding='utf-8') as f:\n    if not any(pattern.search(json.loads(line).get('text', '')) for line in f):\n        raise SystemExit('Markdown links not found')\nprint('OK')\nPY`

5. Обработка несуществующего канала (неинтерактивно)
   - Запустить: `python parse.py @channel_does_not_exist_123 --limit 1`
   - Убедиться, что скрипт завершился с сообщением `Channel not found`
