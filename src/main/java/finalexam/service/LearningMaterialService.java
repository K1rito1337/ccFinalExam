package finalexam.service;

import finalexam.model.LearningMaterial;
import finalexam.repository.LearningMaterialRepository;

import java.net.URI;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

public class LearningMaterialService {
    private static final Set<String> ALLOWED_TYPES = Set.of("PDF", "VIDEO", "ARTICLE", "PRESENTATION", "LINK");
    private final LearningMaterialRepository repository;

    public LearningMaterialService(LearningMaterialRepository repository) {
        this.repository = repository;
    }

    public List<LearningMaterial> findAll() {
        return repository.findAll();
    }

    public Optional<LearningMaterial> findById(String id) {
        requireId(id);
        return repository.findById(id);
    }

    public List<LearningMaterial> findByCourseId(String courseId) {
        if (courseId == null || courseId.isBlank()) {
            throw new IllegalArgumentException("Course ID is required.");
        }
        return repository.findByCourseId(courseId.trim());
    }

    public LearningMaterial create(LearningMaterial material) {
        validate(material);
        String id = material.getId() == null || material.getId().isBlank()
                ? UUID.randomUUID().toString()
                : material.getId();
        return repository.save(normalized(id, material));
    }

    public boolean update(String id, LearningMaterial material) {
        requireId(id);
        validate(material);
        LearningMaterial updated = normalized(id, material);
        return repository.update(id, updated);
    }

    public boolean delete(String id) {
        requireId(id);
        return repository.delete(id);
    }

    private static void validate(LearningMaterial material) {
        if (material == null) {
            throw new IllegalArgumentException("Learning material is required.");
        }
        if (material.getCourseId() == null || material.getCourseId().isBlank()) {
            throw new IllegalArgumentException("Course ID is required.");
        }
        if (material.getCourseId().trim().length() > 100) {
            throw new IllegalArgumentException("Course ID must be 100 characters or fewer.");
        }
        if (material.getTitle() == null || material.getTitle().isBlank()) {
            throw new IllegalArgumentException("Title is required.");
        }
        if (material.getTitle().trim().length() > 200) {
            throw new IllegalArgumentException("Title must be 200 characters or fewer.");
        }
        if (material.getType() == null || !ALLOWED_TYPES.contains(material.getType().trim().toUpperCase())) {
            throw new IllegalArgumentException("Type must be PDF, VIDEO, ARTICLE, PRESENTATION, or LINK.");
        }
        if (material.getResourceUrl() == null || material.getResourceUrl().isBlank()) {
            throw new IllegalArgumentException("Resource URL is required.");
        }
        try {
            URI uri = URI.create(material.getResourceUrl().trim());
            String scheme = uri.getScheme();
            if (uri.getHost() == null || scheme == null
                    || !(scheme.equalsIgnoreCase("http") || scheme.equalsIgnoreCase("https"))) {
                throw new IllegalArgumentException("Resource URL must be a valid HTTP or HTTPS URL.");
            }
        } catch (IllegalArgumentException exception) {
            throw new IllegalArgumentException("Resource URL must be a valid HTTP or HTTPS URL.");
        }
    }

    private static LearningMaterial normalized(String id, LearningMaterial material) {
        return new LearningMaterial(id, material.getCourseId().trim(), material.getTitle().trim(),
                descriptionOrEmpty(material), material.getType().trim().toUpperCase(),
                material.getResourceUrl().trim());
    }

    private static void requireId(String id) {
        if (id == null || id.isBlank()) {
            throw new IllegalArgumentException("ID is required.");
        }
    }

    private static String descriptionOrEmpty(LearningMaterial material) {
        return material.getDescription() == null ? "" : material.getDescription().trim();
    }
}
