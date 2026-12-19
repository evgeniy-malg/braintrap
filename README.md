# BrainTrap

Тренажёр критического мышления: разбирай дела, находи ловушки в рассуждениях
и смотри в профиле, на чём тебя ловят чаще всего.

## Что нужно

- [Python](https://www.python.org/downloads/) 3.11 или новее, мы проверяем на 3.12
- [Git](https://git-scm.com/downloads/)

## Установка

Склонируйте проект:

```bash
git clone https://lyceum.gitlab.yandexcloud.net/django/2026/autumn/course/projects/team-2.git
cd team-2
```

Создайте виртуальное окружение и активируйте его.

Linux и macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (cmd):

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Установите зависимости:

```bash
pip install -r requirements/dev.txt
```

- `prod.txt` — только для запуска сайта
- `test.txt` — плюс flake8, чтобы проверять код и запускать тесты
- `dev.txt` — плюс black, для разработки

Скопируйте файл настроек. Linux и macOS:

```bash
cp .env.example .env
```

Windows:

```bat
copy .env.example .env
```

В `.env` три настройки:

- `DJANGO_SECRET_KEY` — секретный ключ
- `DJANGO_DEBUG` — режим отладки
- `DJANGO_ALLOWED_HOSTS` — адреса сайта через запятую

## Запуск

```bash
cd braintrap
python3 manage.py migrate
python3 manage.py loaddata fixtures/data.json
python3 manage.py loaddata fixtures/illusions.json
python3 manage.py loaddata fixtures/stat_questions.json
python3 manage.py createsuperuser
python3 manage.py runserver
```

`loaddata` загружает дела, ловушки, допросы, иллюзии и вопросы для комнаты интуиции.
Картинки иллюзий уже лежат в `media/illusions`.
На Windows пишите `python` вместо `python3`.

После запуска:

- каталог дел — http://localhost:8000/cases/
- админка — http://localhost:8000/admin/

## Проверка кода

Из корня проекта:

```bash
flake8 .
black --check .
djlint braintrap/templates --check
```

Если djlint нашёл неровные отступы в шаблонах, исправить их можно автоматически:

```bash
djlint braintrap/templates --reformat
```

Тесты, из папки `braintrap`:

```bash
python3 manage.py test
```

## Структура базы данных

![Схема базы данных](docs/db_diagram.png)

Ключевые связи моделей:

- **Расследования (`cases`):** каждый `Verdict` привязан к `User`, `Case` и выбранному `Option` этого же дела. Четыре
  строки `Confidence` хранят распределение процентов (в сумме `100%`) по всем четырём `Option` того же дела.
- **Приглашения и дружба (`users`):** `UserInvite` принадлежит одному пользователю (`OneToOneField`). Взаимная дружба
  в `Friendship` хранится двумя направленными записями (`user -> friend` и `friend -> user`), которые создаются атомарно
  в одной транзакции.

