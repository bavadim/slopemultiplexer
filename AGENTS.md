# Repository Guidelines

## Project Structure & Module Organization

- `parse.py` — основной CLI-скрипт, который подключается к Telegram и выводит сообщения в формате JSON Lines.
- `requirements.txt` — зависимости Python.
- `README.md` — инструкция по установке и запуску.
- `TEST_Plan.md` — ручной план проверок.

Проект небольшой и плоский: все рабочие файлы лежат в корне репозитория.

## Build, Test, and Development Commands

- `python -m venv .venv` — создать виртуальное окружение.
- `source .venv/bin/activate` — активировать окружение.
- `pip install -r requirements.txt` — установить зависимости.
- `python parse.py <channel> --limit <count>` — запустить парсер (пример: `python parse.py @telegram --limit 10`).

Автоматизированных тестов пока нет; используйте `TEST_Plan.md` для ручных проверок.

## Coding Style & Naming Conventions

- Язык: Python 3.
- Отступы: 4 пробела.
- Имена: `snake_case` для функций и переменных, `UPPER_CASE` для констант окружения.
- Скрипты запускаются как CLI (см. `if __name__ == "__main__":`).

Форматтеры и линтеры не настроены. Если добавляете их, опишите в `README.md`.

## Testing Guidelines

Тестовый фреймворк не используется. Ручные проверки описаны в `TEST_Plan.md`:
- проверка авторизации и создания сессии;
- проверка лимита сообщений;
- проверка формата JSON Lines;
- проверка ошибок при несуществующем канале.

Если добавите автоматические тесты, размещайте их в `tests/` и запускайте через `pytest`.

## Commit & Pull Request Guidelines

История git в репозитории отсутствует, поэтому нет зафиксированных правил для коммитов.
Рекомендации:
- Коммит-сообщения в повелительном наклонении: `Add parser options`, `Fix JSON output`.
- В PR указывать краткое описание изменений и шаги проверки (например, команда запуска и ожидаемый результат).

## Security & Configuration Tips

- Требуются переменные окружения `TELEGRAM_API_ID` и `TELEGRAM_API_HASH`.
- Файл сессии `slope.session` содержит чувствительные данные — не коммитьте его.
