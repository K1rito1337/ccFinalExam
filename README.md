# Learning Material in an LMS

Учебный CRUD-проект для управления учебными материалами LMS. Java-приложение использует Repository Pattern и может переключаться между PostgreSQL и MongoDB настройкой `DB_TYPE`. Веб-приложение состоит из Node.js REST API и простого интерфейса на HTML, CSS и обычном JavaScript без фронтенд-фреймворков. Веб-часть подключается к PostgreSQL.

## Доменная модель

Сущность `LearningMaterial` описывает учебный ресурс, привязанный к курсу.

| Поле | Тип | Назначение |
|---|---|---|
| `id` | UUID / строка | Идентификатор учебного материала |
| `courseId` | строка | Идентификатор курса LMS |
| `title` | строка | Название материала |
| `description` | строка | Краткое описание |
| `type` | строка | `PDF`, `VIDEO`, `ARTICLE`, `PRESENTATION` или `LINK` |
| `resourceUrl` | URL | Ссылка на учебный ресурс |

`courseId` ссылается на курс LMS, но таблица или коллекция курсов в рамках этого CRUD-проекта не хранится.

## Архитектура

```mermaid
flowchart LR
    UI["Браузер: HTML / CSS / JavaScript"] -->|"HTTP, JSON /items"| API["Node.js REST API"]
    API -->|"SQL"| PG[("PostgreSQL")]

    CLI["Java CLI"] --> S["LearningMaterialService"]
    S --> R["LearningMaterialRepository"]
    R --> PR["PostgresLearningMaterialRepository"]
    R --> MR["MongoLearningMaterialRepository"]
    PR -->|JDBC| PG
    MR -->|"MongoDB Java Driver"| MDB[("MongoDB")]
```

Java-сервис зависит только от интерфейса `LearningMaterialRepository`. Фабрика выбирает PostgreSQL- или MongoDB-реализацию при запуске. Node.js API самостоятельно работает только с PostgreSQL; данные между двумя базами автоматически не синхронизируются.

### Java Repository Pattern

| Компонент | Назначение |
|---|---|
| `LearningMaterial` | Модель учебного материала |
| `LearningMaterialRepository` | Интерфейс CRUD-операций |
| `PostgresLearningMaterialRepository` | SQL-реализация через JDBC |
| `MongoLearningMaterialRepository` | Документная реализация через MongoDB Java Driver |
| `LearningMaterialService` | Проверка данных и бизнес-логика |
| `RepositoryFactory` | Выбор реализации по `DB_TYPE` |
| `Main` | Java CLI для демонстрации CRUD |

В Java CLI пункт `2` ищет по `Course ID` и выводит все материалы, привязанные к этому курсу. Обновление и удаление выполняются по уникальному ID самого материала.

## Базы данных

### PostgreSQL

Таблица `learning_materials` создаётся скриптом `src/main/resources/schema.sql`:

```sql
CREATE TABLE IF NOT EXISTS learning_materials (
    id           VARCHAR(36) PRIMARY KEY,
    course_id    VARCHAR(100) NOT NULL,
    title        VARCHAR(200) NOT NULL,
    description  TEXT NOT NULL DEFAULT '',
    type         VARCHAR(20) NOT NULL CHECK (type IN ('PDF', 'VIDEO', 'ARTICLE', 'PRESENTATION', 'LINK')),
    resource_url TEXT NOT NULL
);
```

Java подключается через JDBC. Node.js использует пакет `pg`.

### MongoDB

Java использует базу из `MONGODB_DATABASE` и коллекцию `learningMaterials`. Пример документа:

```json
{
  "id": "5cc0f8f4-2adf-4a56-99b8-d33740c99e45",
  "courseId": "CS101",
  "title": "Introduction to Databases",
  "description": "Основы реляционных баз данных",
  "type": "PDF",
  "resourceUrl": "https://lms.example.edu/files/databases.pdf"
}
```

Java-репозиторий создаёт уникальный индекс по `id` в выбранной базе. Скрипт `database/mongo-init.js` выполняет ту же инициализацию для базы `lms_db`.

## Веб-приложение

Фронтенд находится в `web/public/`: `index.html` — форма и список, `styles.css` — оформление, `app.js` — запросы через `fetch()` и динамическое отображение материалов. Фреймворки не используются.

API сохраняет пути `/items`, указанные в задании; каждая запись на этих маршрутах является `LearningMaterial`.

| Метод и путь | Действие |
|---|---|
| `GET /items` | Получить список материалов |
| `GET /items/:id` | Получить материал по ID |
| `POST /items` | Создать материал |
| `PUT /items/:id` | Обновить материал |
| `DELETE /items/:id` | Удалить материал |

## Переменные окружения

Скопируйте `.env.example` в корневой `.env` и укажите свои параметры подключения. Корневой `.env` исключён из Git. Node.js загружает его через `dotenv`, Java — через `finalexam.config.Environment`. Системные переменные окружения имеют приоритет над значениями файла.

```text
DB_TYPE=postgres
PGHOST=localhost
PGPORT=5432
PGDATABASE=lms_db
PGUSER=postgres
PGPASSWORD=change_me
PG_URL=
MONGODB_URI=mongodb://localhost:27017
MONGODB_DATABASE=lms_db
PORT=3000
```

Для Java выберите `DB_TYPE=postgres` или `DB_TYPE=mongo`. Веб-приложение всегда использует параметры `PG*`, независимо от `DB_TYPE`.

## Локальный запуск

1. Если корневого `.env` ещё нет, создайте его копированием `.env.example`. Настройте пароль PostgreSQL и URI MongoDB.
2. Создайте PostgreSQL-базу, указанную в `PGDATABASE`, и выполните `src/main/resources/schema.sql`, например:

   ```powershell
   psql -U postgres -d lms_db -f src/main/resources/schema.sql
   ```

3. Запустите веб-приложение из каталога `web`:

   ```powershell
   cd web
   npm install
   npm start
   ```

4. Откройте `http://localhost:3000`.
5. Для Java установите JDK 17+ и Maven, откройте проект как Maven-проект и запустите `finalexam.Main` из IDE или `mvn exec:java` из корня проекта. Рабочий каталог Java-запуска должен быть корнем проекта.

Чтобы переключить Java на MongoDB, установите `DB_TYPE=mongo` в `.env` и перезапустите приложение. MongoDB должен быть доступен по `MONGODB_URI`.

## Диаграммы

- [UML Class Diagram](docs/diagrams/uml-class.md)
- [Deployment Diagram](docs/diagrams/deployment.md)
- [ER Diagram](docs/diagrams/er-diagram.md)

## Отчёт и защита

Подготовлены [отчёт в Markdown](docs/report-template.md) и [PDF-версия](output/pdf/Learning_Material_in_an_LMS_Report.pdf). В PDF включены титульная страница, анализ требований, UML class, deployment и ER diagrams, заметки по реализации, заключение и ссылка на Git-репозиторий.

Итоговый PDF нужно отправить на **cceken@ku.edu.kz** до устного экзамена. Для защиты также нужны презентация, речь на 5 минут и live demo приложения на ноутбуке.

## Структура проекта

```text
.
├── .env.example
├── database/mongo-init.js
├── docs/diagrams/
│   ├── uml-class.md
│   ├── deployment.md
│   └── er-diagram.md
├── docs/report-template.md
├── src/main/java/finalexam/
│   ├── Main.java
│   ├── config/Environment.java
│   ├── model/LearningMaterial.java
│   ├── repository/LearningMaterialRepository.java
│   ├── repository/RepositoryFactory.java
│   ├── repository/postgres/PostgresLearningMaterialRepository.java
│   ├── repository/mongo/MongoLearningMaterialRepository.java
│   └── service/LearningMaterialService.java
├── src/main/resources/schema.sql
└── web/
    ├── server.js
    ├── src/config/
    └── public/
        ├── index.html
        ├── styles.css
        └── app.js
```

## Состояние проекта

Реализован CRUD для учебных материалов: Java CLI с PostgreSQL/MongoDB-репозиториями, Node.js API с PostgreSQL и браузерный интерфейс без фреймворков. По подтверждению студента, CRUD-сценарии проверены для обеих Java-конфигураций и веб-приложения. Для защиты остаются презентация, пятиминутная речь и локальная демонстрация.
