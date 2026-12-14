# Deployment Diagram

При локальной демонстрации браузер, Node.js и Java-приложение могут работать на ноутбуке студента. PostgreSQL и MongoDB показаны как отдельные службы. Веб-приложение использует только PostgreSQL, а Java выбирает одну из баз при запуске.

```mermaid
flowchart LR
    subgraph Client["Клиент"]
        Browser["Web browser"]
    end

    subgraph AppHost["Application host / laptop"]
        WebFiles["Static frontend<br/>HTML + CSS + vanilla JS"]
        NodeServer["Node.js + Express<br/>REST API"]
        JavaApp["Java CLI application"]
        RepoFactory["RepositoryFactory"]
        Config{"DB_TYPE configuration"}
        PgRepo["PostgresLearningMaterialRepository"]
        MongoRepo["MongoLearningMaterialRepository"]
    end

    subgraph DatabaseHost["Database services"]
        PostgreSQL[("PostgreSQL<br/>PGDATABASE / learning_materials table")]
        MongoDB[("MongoDB<br/>MONGODB_DATABASE / learningMaterials collection")]
    end

    Browser -->|"HTTP: page, CSS, JS"| NodeServer
    NodeServer -->|"serves"| WebFiles
    Browser -->|"HTTP + JSON: /items CRUD"| NodeServer
    NodeServer -->|"pg driver / SQL"| PostgreSQL

    JavaApp --> RepoFactory
    RepoFactory --> Config
    Config -->|"postgres"| PgRepo
    Config -->|"mongo"| MongoRepo
    PgRepo -->|"JDBC"| PostgreSQL
    MongoRepo -->|"MongoDB Java Driver"| MongoDB
```

Стрелки от приложений к базам показывают подключения и выполнение запросов. Между PostgreSQL и MongoDB автоматической синхронизации нет.
