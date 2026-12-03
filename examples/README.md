# Examples

## FastAPI BackgroundTasks

[Example source](fastapi-background-tasks/main.py) · [Код примера](fastapi-background-tasks/main.py)

The example sends an HTTP response before running a background task. Run the commands below in PowerShell from the repository root with the existing `.venv`.

Пример отправляет HTTP-ответ до начала фоновой задачи. Выполните команды ниже в PowerShell из корня репозитория с уже созданной `.venv`.

```powershell
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn
.\.venv\Scripts\python.exe .\examples\fastapi-background-tasks\main.py
```

Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) or run this command in a second terminal.

Откройте [http://127.0.0.1:8000/](http://127.0.0.1:8000/) или выполните команду во втором терминале.

```powershell
curl.exe -i http://127.0.0.1:8000/
```

`GET /` returns **202 Accepted** with `{"status": "accepted"}`. Each request schedules a task that prints `start` in the server terminal and `done` five seconds later.

`GET /` возвращает **202 Accepted** с телом `{"status": "accepted"}`. Каждый запрос добавляет фоновую задачу, которая печатает `start` в терминале сервера и через пять секунд печатает `done`.
