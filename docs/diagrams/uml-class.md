# UML Class Diagram

Диаграмма показывает Java-классы и логические модули Node.js. В Java конкретный репозиторий реализует интерфейс `LearningMaterialRepository`; `LearningMaterialService` работает только через этот интерфейс. Веб API использует имена маршрутов `/items`, как указано в задании, для управления учебными материалами.

```mermaid
classDiagram
    direction LR

    class Main {
        +main(args)
        -runMenu(scanner, service)
    }
    class RepositoryFactory {
        +createFromEnvironment() LearningMaterialRepository
    }
    class LearningMaterialService {
        -repository LearningMaterialRepository
        +findAll() List~LearningMaterial~
        +findById(id) Optional~LearningMaterial~
        +findByCourseId(courseId) List~LearningMaterial~
        +create(material) LearningMaterial
        +update(id, material) boolean
        +delete(id) boolean
    }
    class LearningMaterialRepository {
        <<interface>>
        +findAll() List~LearningMaterial~
        +findById(id) Optional~LearningMaterial~
        +findByCourseId(courseId) List~LearningMaterial~
        +save(material) LearningMaterial
        +update(id, material) boolean
        +delete(id) boolean
        +close() void
    }
    class PostgresLearningMaterialRepository {
        -url String
        -username String
        -password String
        +findAll() List~LearningMaterial~
        +findById(id) Optional~LearningMaterial~
        +findByCourseId(courseId) List~LearningMaterial~
        +save(material) LearningMaterial
        +update(id, material) boolean
        +delete(id) boolean
    }
    class MongoLearningMaterialRepository {
        -client MongoClient
        -collection MongoCollection
        +findAll() List~LearningMaterial~
        +findById(id) Optional~LearningMaterial~
        +findByCourseId(courseId) List~LearningMaterial~
        +save(material) LearningMaterial
        +update(id, material) boolean
        +delete(id) boolean
        +close() void
    }
    class LearningMaterial {
        +String id
        +String courseId
        +String title
        +String description
        +String type
        +String resourceUrl
    }

    class WebServer {
        +serveStaticFiles()
        +mountItemsRouter()
    }
    class ItemsRoutes {
        +registerRoutes()
        +list()
        +getById(id)
        +create()
        +update(id)
        +remove(id)
    }
    class LearningMaterialsController {
        +list()
        +getById()
        +create()
        +update()
        +remove()
    }
    class LearningMaterialsWebService {
        +listMaterials()
        +getMaterial(id)
        +createMaterial(input)
        +updateMaterial(id, input)
        +deleteMaterial(id)
    }
    class LearningMaterialsWebRepository {
        +findAll()
        +findById(id)
        +insert(material)
        +replace(id, material)
        +remove(id)
    }
    class DatabasePool {
        +query(sql, params)
    }

    Main --> RepositoryFactory : selects implementation
    Main --> LearningMaterialService : creates
    RepositoryFactory ..> LearningMaterialRepository : returns
    LearningMaterialService --> LearningMaterialRepository : depends on
    LearningMaterialService ..> LearningMaterial : validates and processes
    PostgresLearningMaterialRepository ..|> LearningMaterialRepository
    MongoLearningMaterialRepository ..|> LearningMaterialRepository
    PostgresLearningMaterialRepository ..> LearningMaterial : maps rows
    MongoLearningMaterialRepository ..> LearningMaterial : maps documents

    WebServer --> ItemsRoutes : mounts
    ItemsRoutes --> LearningMaterialsController : dispatches
    LearningMaterialsController --> LearningMaterialsWebService : calls
    LearningMaterialsWebService --> LearningMaterialsWebRepository : calls
    LearningMaterialsWebRepository --> DatabasePool : executes SQL
```

`ItemsRoutes`, `LearningMaterialsController`, `LearningMaterialsWebService` и `LearningMaterialsWebRepository` — ES-модули, а не отдельные JavaScript-классы. На UML-диаграмме они обозначают компоненты веб-приложения и их обязанности.
