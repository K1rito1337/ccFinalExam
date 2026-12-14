package finalexam.repository;

import finalexam.config.Environment;
import finalexam.repository.mongo.MongoLearningMaterialRepository;
import finalexam.repository.postgres.PostgresLearningMaterialRepository;

public final class RepositoryFactory {
    private RepositoryFactory() {
    }

    public static LearningMaterialRepository createFromEnvironment() {
        String type = Environment.get("DB_TYPE", "postgres").trim().toLowerCase();
        return switch (type) {
            case "postgres", "postgresql" -> new PostgresLearningMaterialRepository(
                    env("PG_URL", "jdbc:postgresql://" + env("PGHOST", "localhost") + ":"
                            + env("PGPORT", "5432") + "/" + env("PGDATABASE", "lms_db")),
                    env("PGUSER", "postgres"),
                    env("PGPASSWORD", "")
            );
            case "mongo", "mongodb" -> new MongoLearningMaterialRepository(
                    env("MONGODB_URI", "mongodb://localhost:27017"),
                    env("MONGODB_DATABASE", "lms_db")
            );
            default -> throw new IllegalArgumentException(
                    "Unsupported DB_TYPE '" + type + "'. Use postgres or mongo.");
        };
    }

    private static String env(String key, String defaultValue) {
        return Environment.get(key, defaultValue);
    }
}
