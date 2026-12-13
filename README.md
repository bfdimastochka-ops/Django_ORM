# Система керування шкільним розкладом (Django ORM + SQLite)

Консольний застосунок для керування навчальним процесом (предмети, вчителі, класи, учні, розклад занять та оцінки), побудований на базі **Django ORM** та **SQLite**.

## Структура проєкту

- `school_system/` — конфігурація Django-проєкту.
- `schedule/models.py` — моделі бази даних (`Subject`, `Teacher`, `SchoolClass`, `Student`, `Schedule`, `Grade`).
- `schedule/services.py` — бізнес-логіка, CRUD-операції та валідація даних.
- `schedule/cli.py` — інтерактивне консольне меню.
- `schedule/management/commands/cli.py` — Django management-команда для запуску CLI.
- `schedule/tests.py` — модульні тести моделей та сервісного шару.
- `main.py` — точка входу для швидкого запуску консольного інтерфейсу.

## Встановлення та запуск

1. **Створіть та активуйте віртуальне середовище:**

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   *(Для Linux/macOS: `source .venv/bin/activate`)*

2. **Встановіть залежності:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Застосуйте міграції бази даних:**

   ```bash
   python manage.py migrate
   ```

4. **Запустіть консольний інтерфейс:**

   ```bash
   python main.py
   ```

   Або через команду Django:

   ```bash
   python manage.py cli
   ```

## Запуск тестів

```bash
python manage.py test
```
