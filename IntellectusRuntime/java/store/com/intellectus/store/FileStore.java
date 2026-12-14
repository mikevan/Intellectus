package com.intellectus.store;

import com.intellectus.api.KnowledgeStore;
import java.io.IOException;
import java.nio.file.*;

public final class FileStore implements KnowledgeStore {
    private final Path root;

    public FileStore(Path directory) throws IOException {
        root = Files.createDirectories(directory);
    }

    private Path path(String key) {
        if (!key.matches("[a-z][a-z0-9-]{0,63}")) throw new IllegalArgumentException("Invalid key");
        return root.resolve(key + ".ndjson");
    }

    public synchronized void put(String key, String document) throws IOException {
        Path target = path(key);
        Path staging = Files.createTempFile(root, "pending-", ".tmp");
        try {
            Files.writeString(staging, document);
            Files.move(staging, target);
        } finally {
            Files.deleteIfExists(staging);
        }
    }

    public synchronized String read(String key) throws IOException {
        return Files.readString(path(key));
    }
}
