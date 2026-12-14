package com.intellectus.api;

/** UTF-8 JSON request/response. Invalid domain input is rejected, never executed. */
public interface SemanticService {
    String invoke(String request) throws Exception;
}
