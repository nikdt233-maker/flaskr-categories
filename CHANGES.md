# Измененные и добавленные файлы

- `flaskr/schema.sql` — таблица `category`, внешний ключ `post.category_id`, стартовые категории.
- `flaskr/db.py` — включение `PRAGMA foreign_keys = ON`.
- `flaskr/category.py` — Blueprint `/categories` (просмотр, добавление, переименование, удаление).
- `flaskr/__init__.py` — регистрация `category.bp`.
- `flaskr/blog.py` — фильтр `category_id` в ленте и выбор категории в `create`/`update`.
- `flaskr/templates/` — обновлены `base.html`, `blog/index.html`, `blog/create.html`, `blog/update.html`, добавлен `category/index.html`.