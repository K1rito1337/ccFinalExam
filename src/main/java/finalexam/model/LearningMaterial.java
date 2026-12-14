package finalexam.model;

public class LearningMaterial {
    private final String id;
    private final String courseId;
    private final String title;
    private final String description;
    private final String type;
    private final String resourceUrl;

    public LearningMaterial(String id, String courseId, String title, String description,
                            String type, String resourceUrl) {
        this.id = id;
        this.courseId = courseId;
        this.title = title;
        this.description = description;
        this.type = type;
        this.resourceUrl = resourceUrl;
    }

    public String getId() {
        return id;
    }

    public String getCourseId() {
        return courseId;
    }

    public String getTitle() {
        return title;
    }

    public String getDescription() {
        return description;
    }

    public String getType() {
        return type;
    }

    public String getResourceUrl() {
        return resourceUrl;
    }

    @Override
    public String toString() {
        return "LearningMaterial{id='%s', courseId='%s', title='%s', description='%s', type='%s', resourceUrl='%s'}"
                .formatted(id, courseId, title, description, type, resourceUrl);
    }
}
