package finalexam.repository.mongo;

import com.mongodb.client.MongoClient;
import com.mongodb.client.MongoClients;
import com.mongodb.client.MongoCollection;
import com.mongodb.client.MongoDatabase;
import com.mongodb.client.model.IndexOptions;
import com.mongodb.client.model.Indexes;
import com.mongodb.client.result.DeleteResult;
import com.mongodb.client.result.UpdateResult;
import finalexam.model.LearningMaterial;
import finalexam.repository.LearningMaterialRepository;
import finalexam.repository.RepositoryException;
import org.bson.Document;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

import static com.mongodb.client.model.Filters.eq;
import static com.mongodb.client.model.Sorts.ascending;

public class MongoLearningMaterialRepository implements LearningMaterialRepository {
    private final MongoClient client;
    private final MongoCollection<Document> collection;

    public MongoLearningMaterialRepository(String uri, String databaseName) {
        this.client = MongoClients.create(uri);
        MongoDatabase database = client.getDatabase(databaseName);
        this.collection = database.getCollection("learningMaterials");
        try {
            this.collection.createIndex(Indexes.ascending("id"), new IndexOptions().unique(true));
        } catch (RuntimeException exception) {
            this.client.close();
            throw new RepositoryException("Could not initialize MongoDB learningMaterials collection: "
                    + exception.getMessage(), exception);
        }
    }

    @Override
    public List<LearningMaterial> findAll() {
        try {
            List<LearningMaterial> materials = new ArrayList<>();
            for (Document document : collection.find().sort(ascending("title"))) {
                materials.add(toMaterial(document));
            }
            return materials;
        } catch (RuntimeException exception) {
            throw failure("list learning materials", exception);
        }
    }

    @Override
    public Optional<LearningMaterial> findById(String id) {
        try {
            return Optional.ofNullable(collection.find(eq("id", id)).first())
                    .map(MongoLearningMaterialRepository::toMaterial);
        } catch (RuntimeException exception) {
            throw failure("find learning material", exception);
        }
    }

    @Override
    public List<LearningMaterial> findByCourseId(String courseId) {
        try {
            List<LearningMaterial> materials = new ArrayList<>();
            for (Document document : collection.find(eq("courseId", courseId)).sort(ascending("title"))) {
                materials.add(toMaterial(document));
            }
            return materials;
        } catch (RuntimeException exception) {
            throw failure("find learning materials by course ID", exception);
        }
    }

    @Override
    public LearningMaterial save(LearningMaterial material) {
        try {
            collection.insertOne(toDocument(material));
            return material;
        } catch (RuntimeException exception) {
            throw failure("save learning material", exception);
        }
    }

    @Override
    public boolean update(String id, LearningMaterial material) {
        try {
            UpdateResult result = collection.replaceOne(eq("id", id), toDocument(material));
            return result.getMatchedCount() > 0;
        } catch (RuntimeException exception) {
            throw failure("update learning material", exception);
        }
    }

    @Override
    public boolean delete(String id) {
        try {
            DeleteResult result = collection.deleteOne(eq("id", id));
            return result.getDeletedCount() > 0;
        } catch (RuntimeException exception) {
            throw failure("delete learning material", exception);
        }
    }

    @Override
    public void close() {
        client.close();
    }

    private static Document toDocument(LearningMaterial material) {
        return new Document("id", material.getId())
                .append("courseId", material.getCourseId())
                .append("title", material.getTitle())
                .append("description", material.getDescription())
                .append("type", material.getType())
                .append("resourceUrl", material.getResourceUrl());
    }

    private static LearningMaterial toMaterial(Document document) {
        return new LearningMaterial(
                document.getString("id"),
                document.getString("courseId"),
                document.getString("title"),
                document.getString("description"),
                document.getString("type"),
                document.getString("resourceUrl")
        );
    }

    private static RepositoryException failure(String action, RuntimeException exception) {
        return new RepositoryException("Could not " + action + ": " + exception.getMessage(), exception);
    }
}
