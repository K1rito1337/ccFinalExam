# ER Diagram

ER-диаграмма показывает логическую структуру `LearningMaterial`: в PostgreSQL она хранится в таблице `learning_materials`, а в MongoDB — в коллекции `learningMaterials`. `courseId` указывает на курс LMS, который находится за пределами этого CRUD-проекта.

```mermaid
erDiagram
    COURSE {
        string id PK "ID курса LMS, хранится внешней системой"
    }

    LEARNING_MATERIAL {
        string id PK "Уникальный UUID"
        string course_id "Внешний ID курса LMS"
        string title "Название, обязательно"
        string description "Описание"
        string type "PDF / VIDEO / ARTICLE / PRESENTATION / LINK"
        string resource_url "Ссылка на ресурс"
    }

    COURSE ||--o{ LEARNING_MATERIAL : contains
```

Связь на диаграмме концептуальная: один курс может содержать несколько учебных материалов, каждый материал связан с одним курсом. Сущность `Course` находится во внешней LMS и не хранится в этой базе; поэтому `course_id` в PostgreSQL и `courseId` в MongoDB не имеют локального внешнего ключа. Поле `id` учебного материала — первичный ключ PostgreSQL и уникальное поле с индексом в MongoDB; MongoDB дополнительно хранит служебное `_id`.
