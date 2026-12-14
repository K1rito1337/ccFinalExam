package finalexam.repository.postgres;

import finalexam.model.LearningMaterial;
import finalexam.repository.LearningMaterialRepository;
import finalexam.repository.RepositoryException;

import java.sql.Connection;
import java.sql.DriverManager;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

public class PostgresLearningMaterialRepository implements LearningMaterialRepository {
    private final String url;
    private final String username;
    private final String password;

    public PostgresLearningMaterialRepository(String url, String username, String password) {
        this.url = url;
        this.username = username;
        this.password = password;
    }

    @Override
    public List<LearningMaterial> findAll() {
        String sql = "SELECT id, course_id, title, description, type, resource_url "
                + "FROM learning_materials ORDER BY course_id, title";
        try (Connection connection = connect();
             PreparedStatement statement = connection.prepareStatement(sql);
             ResultSet resultSet = statement.executeQuery()) {
            List<LearningMaterial> materials = new ArrayList<>();
            while (resultSet.next()) {
                materials.add(mapRow(resultSet));
            }
            return materials;
        } catch (SQLException exception) {
            throw failure("list learning materials", exception);
        }
    }

    @Override
    public Optional<LearningMaterial> findById(String id) {
        String sql = "SELECT id, course_id, title, description, type, resource_url "
                + "FROM learning_materials WHERE id = ?";
        try (Connection connection = connect();
             PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setString(1, id);
            try (ResultSet resultSet = statement.executeQuery()) {
                return resultSet.next() ? Optional.of(mapRow(resultSet)) : Optional.empty();
            }
        } catch (SQLException exception) {
            throw failure("find learning material", exception);
        }
    }

    @Override
    public List<LearningMaterial> findByCourseId(String courseId) {
        String sql = "SELECT id, course_id, title, description, type, resource_url "
                + "FROM learning_materials WHERE course_id = ? ORDER BY title";
        try (Connection connection = connect();
             PreparedStatement statement = connection.prepareStatement(sql)) {
            statement.setString(1, courseId);
            try (ResultSet resultSet = statement.executeQuery()) {
                List<LearningMaterial> materials = new ArrayList<>();
                while (resultSet.next()) {
                    materials.add(mapRow(resultSet));
                }
                return materials;
            }
        } catch (SQLException exception) {
            throw failure("find learning materials by course ID", exception);
        }
    }

    @Override
    public LearningMaterial save(LearningMaterial material) {
        String sql = "INSERT INTO learning_materials "
                + "(id, course_id, title, description, type, resource_url) VALUES (?, ?, ?, ?, ?, ?)";
        try (Connection connection = connect();
             PreparedStatement statement = connection.prepareStatement(sql)) {
            bindMaterial(statement, material, true);
            statement.executeUpdate();
            return material;
        } catch (SQLException exception) {
            throw failure("save learning material", exception);
        }
    }

    @Override
    public boolean update(String id, LearningMaterial material) {
        String sql = "UPDATE learning_materials SET course_id = ?, title = ?, description = ?, "
                + "type = ?, resource_url = ? WHERE id = ?";
        try (Connection connection = connect();
             PreparedStatement statement = connection.prepareStatement(sql)) {
            bindMaterial(statement, material, false);
            statement.setString(6, id);
            return statement.executeUpdate() > 0;
        } catch (SQLException exception) {
            throw failure("update learning material", exception);
        }
    }

    @Override
    public boolean delete(String id) {
        try (Connection connection = connect();
             PreparedStatement statement = connection.prepareStatement(
                     "DELETE FROM learning_materials WHERE id = ?")) {
            statement.setString(1, id);
            return statement.executeUpdate() > 0;
        } catch (SQLException exception) {
            throw failure("delete learning material", exception);
        }
    }

    private Connection connect() throws SQLException {
        return DriverManager.getConnection(url, username, password);
    }

    private static LearningMaterial mapRow(ResultSet resultSet) throws SQLException {
        return new LearningMaterial(
                resultSet.getString("id"),
                resultSet.getString("course_id"),
                resultSet.getString("title"),
                resultSet.getString("description"),
                resultSet.getString("type"),
                resultSet.getString("resource_url")
        );
    }

    private static void bindMaterial(PreparedStatement statement, LearningMaterial material,
                                     boolean includeId) throws SQLException {
        int offset = 1;
        if (includeId) {
            statement.setString(offset++, material.getId());
        }
        statement.setString(offset++, material.getCourseId());
        statement.setString(offset++, material.getTitle());
        statement.setString(offset++, material.getDescription());
        statement.setString(offset++, material.getType());
        statement.setString(offset, material.getResourceUrl());
    }

    private static RepositoryException failure(String action, SQLException exception) {
        return new RepositoryException("Could not " + action + ": " + exception.getMessage(), exception);
    }
}
