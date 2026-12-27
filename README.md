# itr-wt-02-2026
Информационно-технологические решения на базе web-технологий

## Вход после обновления до ДЗ №9

Перед первым запуском выполните `python init_db.py` для обновления `blog.sqlite`. Для входа пользователей без пароля
или со старым хешем SHA-256 нужно пересоздать через `POST /users/create`
с полями `username`, `first_name`, `last_name` и `password`.

Отправьте `username` и `password` на `POST /login`. Передавайте полученный
`data.token` в заголовке `Authorization: Bearer <токен>` для создания поста
(`POST /posts/create`, поля `title` и `text`), удаления своего
поста (`DELETE /posts/delete?uuid=…`) и выхода (`POST /logout`).
