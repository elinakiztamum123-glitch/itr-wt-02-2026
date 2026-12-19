# Домашнее задание к уроку 6. HTTP API

Сдаётся в ветке `hw-6` от `lesson-6`:

```bash
git switch -c hw-6 lesson-6
```

Для всех задач: `pytest` в консоли контейнера проходит, `uvx ruff check .` и `uvx ruff format --check .` (в консоли контейнера) без замечаний, аннотации на всех сигнатурах.

## Задача 1. `DELETE /users/delete?username=…` с тестами

Новое действие `DeleteUser` и маршрут в `routes` (метод `DELETE`). Нужен метод удаления в репозитории; если домашнее задание урока 4 (`delete(uuid)`) уже сделано, действие находит пользователя по имени и удаляет по `uuid`.

Критерии приёмки:

- `curl -X DELETE "http://localhost:8000/users/delete?username=ivan"` возвращает 200 и `{"success": true, "data": {}}`; повторный запрос — 404 `User not found: ivan`; без параметра — 400 `No such query param in the request: username`;
- у действия не менее трёх тестов на `InMemoryUsersRepository` с `make_request` (успех, не найден, нет параметра), в стиле `test_find_by_username.py`;
- пользователь после удаления не находится через `GET /users/show`.

## Задача 2. Тест `http_server.application` с поддельным `start_response`

Критерии приёмки:

- тест вызывает `application(environ, start_response)` напрямую; `environ` собран через `setup_testing_defaults`, `start_response` — функция, которая запоминает `status` и `headers` в списке;
- проверен хотя бы случай неизвестного маршрута: статус `404 Not Found`, тело `{"success": false, "reason": "Route not found: GET /nothing"}`, заголовок `Content-Type: application/json; charset=utf-8`;
- в комментарии объясните, какой побочный эффект у импорта `http_server` в тесте и почему из-за него тест маршрутов, которые ходят в базу, не изолирован. Предложите способ изоляции.

## Задача 3. Ответ 405

Если путь есть в таблице маршрутов, но с другим методом, `application` отвечает `405 Method Not Allowed` и заголовком `Allow` со списком допустимых методов.

Критерии приёмки:

- `curl -i -X POST "http://localhost:8000/users/show?username=ivan"` возвращает `405 Method Not Allowed`, заголовок `Allow: GET`, тело в нашем формате `{"success": false, "reason": "…"}`;
- по-прежнему 404 для пути, которого нет ни у одного метода;
- для этого понадобится передавать дополнительные заголовки в `ErrorResponse` или `send`: выберите способ и обоснуйте его в двух предложениях;
- тесты из задачи 2 покрывают оба случая (405 и 404).

Дополнительно (по желанию):

- валидация типов в `json_body_field` или в `CreateUser`: `{"username": 5}` и `{"username": ["a"]}` дают 400 с понятным сообщением, а не 200 и 500; есть тесты на оба случая;
- в ответе 500 вместо `str(error)` возвращается общий текст `Internal server error`, а сама ошибка печатается в терминал (`print` или модуль `logging`); объясните, чем это лучше и что теряем при отладке.
