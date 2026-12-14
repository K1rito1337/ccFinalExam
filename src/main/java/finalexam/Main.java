package finalexam;

import finalexam.model.LearningMaterial;
import finalexam.repository.LearningMaterialRepository;
import finalexam.repository.RepositoryException;
import finalexam.repository.RepositoryFactory;
import finalexam.service.LearningMaterialService;

import java.util.List;
import java.util.Scanner;

public class Main {
    public static void main(String[] args) {
        try (LearningMaterialRepository repository = RepositoryFactory.createFromEnvironment();
             Scanner scanner = new Scanner(System.in)) {
            runMenu(scanner, new LearningMaterialService(repository));
        } catch (RepositoryException exception) {
            System.err.println("Database error: " + exception.getMessage());
            System.err.println("Check the database service and connection environment variables.");
        } catch (IllegalArgumentException exception) {
            System.err.println("Configuration error: " + exception.getMessage());
        }
    }

    private static void runMenu(Scanner scanner, LearningMaterialService service) {
        boolean running = true;
        while (running) {
            System.out.println("\n=== Learning Materials ===");
            System.out.println("1. List learning materials");
            System.out.println("2. Find materials by Course ID");
            System.out.println("3. Create learning material");
            System.out.println("4. Update learning material");
            System.out.println("5. Delete learning material");
            System.out.println("0. Exit");
            System.out.print("Choose: ");

            String choice = scanner.nextLine().trim();
            try {
                switch (choice) {
                    case "1" -> listMaterials(service);
                    case "2" -> findMaterialsByCourse(scanner, service);
                    case "3" -> createMaterial(scanner, service);
                    case "4" -> updateMaterial(scanner, service);
                    case "5" -> deleteMaterial(scanner, service);
                    case "0" -> running = false;
                    default -> System.out.println("Unknown option.");
                }
            } catch (IllegalArgumentException exception) {
                System.out.println("Invalid input: " + exception.getMessage());
            } catch (RepositoryException exception) {
                System.out.println("Database error: " + exception.getMessage());
            }
        }
    }

    private static void listMaterials(LearningMaterialService service) {
        List<LearningMaterial> materials = service.findAll();
        if (materials.isEmpty()) {
            System.out.println("No learning materials found.");
            return;
        }
        materials.forEach(Main::printMaterial);
    }

    private static void findMaterialsByCourse(Scanner scanner, LearningMaterialService service) {
        System.out.print("Course ID: ");
        String courseId = scanner.nextLine().trim();
        List<LearningMaterial> materials = service.findByCourseId(courseId);
        if (materials.isEmpty()) {
            System.out.println("No learning materials found for course " + courseId + ".");
            return;
        }
        materials.forEach(Main::printMaterial);
    }

    private static void createMaterial(Scanner scanner, LearningMaterialService service) {
        LearningMaterial material = readMaterialFields(scanner);
        System.out.println("Learning material created:");
        printMaterial(service.create(material));
    }

    private static void updateMaterial(Scanner scanner, LearningMaterialService service) {
        System.out.print("ID of material to update: ");
        String id = scanner.nextLine().trim();
        boolean updated = service.update(id, readMaterialFields(scanner));
        System.out.println(updated ? "Learning material updated." : "Learning material not found.");
    }

    private static void deleteMaterial(Scanner scanner, LearningMaterialService service) {
        System.out.print("ID of material to delete: ");
        boolean deleted = service.delete(scanner.nextLine().trim());
        System.out.println(deleted ? "Learning material deleted." : "Learning material not found.");
    }

    private static LearningMaterial readMaterialFields(Scanner scanner) {
        System.out.print("Course ID: ");
        String courseId = scanner.nextLine();
        System.out.print("Title: ");
        String title = scanner.nextLine();
        System.out.print("Description: ");
        String description = scanner.nextLine();
        System.out.print("Type (PDF, VIDEO, ARTICLE, PRESENTATION, LINK): ");
        String type = scanner.nextLine();
        System.out.print("Resource URL: ");
        String resourceUrl = scanner.nextLine();
        return new LearningMaterial(null, courseId, title, description, type, resourceUrl);
    }

    private static void printMaterial(LearningMaterial material) {
        System.out.println("ID           : " + material.getId());
        System.out.println("Course ID    : " + material.getCourseId());
        System.out.println("Title        : " + material.getTitle());
        System.out.println("Description  : " + material.getDescription());
        System.out.println("Type         : " + material.getType());
        System.out.println("Resource URL : " + material.getResourceUrl());
        System.out.println("----------------------------------------");
    }
}
