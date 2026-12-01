# BrainTrap

Тренажёр критического мышления в формате детективных расследований:
пользователь разбирает утверждения, ищет в них логические ошибки и
когнитивные ловушки, а профиль показывает, куда чаще всего «заводит»
его мышление.

## Запуск

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements/dev.txt
cp .env.example .env
cd braintrap
python3 manage.py migrate
python3 manage.py createsuperuser
python3 manage.py runserver
```

## Проверка кода

```bash
flake8 .
black --check .
cd braintrap && python3 manage.py test
```
