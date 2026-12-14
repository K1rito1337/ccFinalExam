package finalexam.repository;

import finalexam.model.LearningMaterial;

import java.util.List;
import java.util.Optional;

public interface LearningMaterialRepository extends AutoCloseable {
    List<LearningMaterial> findAll();

    Optional<LearningMaterial> findById(String id);

    List<LearningMaterial> findByCourseId(String courseId);

    LearningMaterial save(LearningMaterial material);

    boolean update(String id, LearningMaterial material);

    boolean delete(String id);

    @Override
    default void close() {
        // Most repositories do not own a long-lived resource.
    }
}
