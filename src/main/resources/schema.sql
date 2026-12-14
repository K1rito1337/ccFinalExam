CREATE TABLE IF NOT EXISTS learning_materials (
    id          VARCHAR(36) PRIMARY KEY,
    course_id   VARCHAR(100) NOT NULL,
    title       VARCHAR(200) NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    type        VARCHAR(20) NOT NULL CHECK (type IN ('PDF', 'VIDEO', 'ARTICLE', 'PRESENTATION', 'LINK')),
    resource_url TEXT NOT NULL
);
