package com.intellectus.api;

import java.io.IOException;

/** Immutable, bundle-local UTF-8 evidence records addressed by stable keys. */
public interface KnowledgeStore {
    void put(String key, String document) throws IOException;
    String read(String key) throws IOException;
}
