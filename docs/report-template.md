# Learning Material in an LMS

## Cover Page

**Project title:** Learning Material in an LMS: A CRUD Application Using Java, PostgreSQL, MongoDB, and Node.js  
**Student name:** Shkyayev Kirill
**Student ID:** Not required
**Course name:** ICT 
**Submission date:** 14.12.2026

\newpage

## 1. Objective

The objective of this project is to develop an application for managing learning materials in a Learning Management System (LMS). The project demonstrates object-oriented design, the Repository Pattern, and CRUD operations with PostgreSQL and MongoDB.

The Java application uses a repository interface so that the storage implementation can be selected through configuration. The web application provides a browser-based interface backed by a Node.js REST API and PostgreSQL.

## 2. Requirement Analysis

### 2.1 Functional Requirements

- Store learning materials with an identifier, course ID, title, description, content type, and resource URL.
- Support create, read, update, and delete operations in the Java application.
- Allow the Java application to use either PostgreSQL or MongoDB without changing service logic.
- Provide REST endpoints for web CRUD operations: `GET /items`, `GET /items/:id`, `POST /items`, `PUT /items/:id`, and `DELETE /items/:id`.
- Display learning materials in a simple browser interface and update the page dynamically after CRUD actions.

### 2.2 Data Requirements

The project manages one main entity, `LearningMaterial`:

| Attribute | Description |
|---|---|
| `id` | Unique material identifier (UUID) |
| `courseId` | Identifier of the associated LMS course |
| `title` | Material title |
| `description` | Short description |
| `type` | `PDF`, `VIDEO`, `ARTICLE`, `PRESENTATION`, or `LINK` |
| `resourceUrl` | HTTP or HTTPS link to the learning resource |

`courseId` refers to a course managed outside this project. The project does not create or manage a Course table or collection.

### 2.3 Non-Functional Requirements

- Keep business logic separate from database access.
- Use prepared SQL statements for PostgreSQL operations.
- Keep database credentials outside source code in environment configuration.
- Use plain HTML, CSS, and JavaScript for the frontend, without a frontend framework.
- Validate required fields and supported material types before saving records.

## 3. UML Class Diagram and Deployment Diagram

### 3.1 UML Class Diagram

The Java service depends on the `LearningMaterialRepository` interface. PostgreSQL and MongoDB repositories implement the same contract. The Node.js web API is organized into route, controller, service, and repository modules.

The rendered UML class diagram is included in the final PDF. The editable Mermaid source is available at [UML Class Diagram](diagrams/uml-class.md).

### 3.2 Deployment Diagram

The browser communicates with the Node.js server over HTTP and JSON. The Node.js server connects to PostgreSQL. The Java application selects either the PostgreSQL or MongoDB repository using `DB_TYPE`.

The rendered deployment diagram is included in the final PDF. The editable Mermaid source is available at [Deployment Diagram](diagrams/deployment.md).

### 3.3 ER Diagram

The ER model includes `LearningMaterial` and its conceptual relationship to an LMS `Course`. Course data is external to this project; `courseId` is stored as a reference but is not enforced by a local foreign key.

The rendered ER diagram is included in the final PDF. The editable Mermaid source is available at [ER Diagram](diagrams/er-diagram.md).

## 4. Design and Implementation Notes

### 4.1 Java Application

`LearningMaterial` represents the domain entity. `LearningMaterialService` validates input and contains application logic. `LearningMaterialRepository` defines the data-access contract. `PostgresLearningMaterialRepository` uses JDBC, while `MongoLearningMaterialRepository` uses the MongoDB Java Driver. `RepositoryFactory` reads `DB_TYPE` and constructs the selected implementation.

The service receives the repository through its constructor. Therefore, switching between PostgreSQL and MongoDB changes the configuration, not the service logic.

### 4.2 Database Design

PostgreSQL stores materials in the `learning_materials` table. MongoDB stores them in the `learningMaterials` collection. Both storage implementations keep the same logical attributes. The MongoDB repository creates a unique index on `id`.

Connection settings are loaded from the root `.env` file. PostgreSQL settings use `PGHOST`, `PGPORT`, `PGDATABASE`, `PGUSER`, and `PGPASSWORD`. Java selects the MongoDB connection using `MONGODB_URI` and `MONGODB_DATABASE`.

### 4.3 Web Application

The Node.js API uses PostgreSQL and exposes the required `/items` CRUD endpoints for `LearningMaterial` records. The frontend is a static HTML page styled with CSS. Its JavaScript uses `fetch()` to call the API, render the materials table, and handle create, edit, and delete actions.

### 4.4 Verification Notes

The student confirmed that the required CRUD workflows were checked for the Java application with PostgreSQL and MongoDB, and for the Node.js web application with PostgreSQL. The checks covered creating, listing, retrieving, updating, and deleting learning materials. The Java application selects its database through `DB_TYPE`; the web application uses PostgreSQL settings from the environment. No test logs or detailed environment versions were supplied for this report.

## 5. Conclusion

The project brings together a Java CRUD application, two interchangeable repository implementations, and a browser-based CRUD application backed by a Node.js API. The `LearningMaterialRepository` interface keeps the Java service independent of the database implementation. `RepositoryFactory` reads `DB_TYPE` and provides either the PostgreSQL or MongoDB repository without changing the service logic. According to the student's confirmation, the required CRUD workflows were verified for both Java database configurations and the web application.

## 6. Source Code

Git repository URL: [https://github.com/K1rito1337/ccFinalExam]

The report PDF must be submitted by email to **cceken@ku.edu.kz** before the oral examination. The project defense requires a presentation, a five-minute speech, and a live demonstration of the application running locally.
