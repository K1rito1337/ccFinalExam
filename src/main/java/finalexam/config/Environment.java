package finalexam.config;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.HashMap;
import java.util.Map;

/** Loads project-root .env values, while allowing real environment variables to override them. */
public final class Environment {
    private static final Map<String, String> DOTENV_VALUES = loadDotenv();

    private Environment() {
    }

    public static String get(String name, String defaultValue) {
        String systemValue = System.getenv(name);
        if (systemValue != null && !systemValue.isBlank()) {
            return systemValue;
        }

        String dotenvValue = DOTENV_VALUES.get(name);
        return dotenvValue == null || dotenvValue.isBlank() ? defaultValue : dotenvValue;
    }

    private static Map<String, String> loadDotenv() {
        Path dotenvPath = Path.of(System.getProperty("user.dir"), ".env");
        if (!Files.isRegularFile(dotenvPath)) {
            return Map.of();
        }

        Map<String, String> values = new HashMap<>();
        try {
            for (String rawLine : Files.readAllLines(dotenvPath, StandardCharsets.UTF_8)) {
                String line = rawLine.trim();
                if (line.startsWith("\uFEFF")) {
                    line = line.substring(1).trim();
                }
                if (line.isEmpty() || line.startsWith("#")) {
                    continue;
                }

                int separator = line.indexOf('=');
                if (separator <= 0) {
                    continue;
                }

                String name = line.substring(0, separator).trim();
                String value = line.substring(separator + 1).trim();
                if (value.length() >= 2 && isQuoted(value)) {
                    value = value.substring(1, value.length() - 1);
                }
                values.put(name, value);
            }
        } catch (IOException exception) {
            throw new IllegalStateException("Could not read .env at " + dotenvPath, exception);
        }
        return Map.copyOf(values);
    }

    private static boolean isQuoted(String value) {
        char first = value.charAt(0);
        char last = value.charAt(value.length() - 1);
        return (first == '"' && last == '"') || (first == '\'' && last == '\'');
    }
}
