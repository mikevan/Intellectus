package com.intellectus.semantic;

import com.google.gson.*;
import com.google.gson.stream.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.*;

final class Json {
    private Json() {}

    static final Gson GSON = new GsonBuilder().disableHtmlEscaping().serializeNulls()
            .setStrictness(Strictness.STRICT).create();

    static void check(boolean ok, String message) {
        if (!ok) throw new IllegalArgumentException(message);
    }

    static JsonObject parse(String input) {
        check(input.getBytes(StandardCharsets.UTF_8).length <= 1048576, "request too large");
        try (var reader = new JsonReader(new StringReader(input))) {
            reader.setStrictness(Strictness.STRICT);
            JsonElement value = read(reader, 0);
            check(reader.peek() == JsonToken.END_DOCUMENT && value.isJsonObject(), "fields");
            return value.getAsJsonObject();
        } catch (IOException | JsonParseException e) {
            throw new IllegalArgumentException("invalid JSON", e);
        }
    }

    private static JsonElement read(JsonReader in, int depth) throws IOException {
        check(depth < 64, "nesting");
        if (in.peek() == JsonToken.BEGIN_OBJECT) {
            in.beginObject();
            var obj = new JsonObject();
            while (in.hasNext()) {
                String key = in.nextName();
                check(!obj.has(key), "duplicate field");
                obj.add(key, read(in, depth + 1));
            }
            in.endObject();
            return obj;
        }
        if (in.peek() == JsonToken.BEGIN_ARRAY) {
            in.beginArray();
            var array = new JsonArray();
            while (in.hasNext()) array.add(read(in, depth + 1));
            in.endArray();
            return array;
        }
        return GSON.fromJson(in, JsonElement.class);
    }

    static JsonObject obj(Object... fields) {
        var result = new JsonObject();
        for (int i=0; i<fields.length; i+=2) result.add((String)fields[i], GSON.toJsonTree(fields[i+1]));
        return result;
    }

    static void fields(JsonObject obj, String keys) {
        check(obj.keySet().equals(Set.of(keys.split(" "))), "fields");
    }

    static boolean text(JsonElement e) {
        return e != null && e.isJsonPrimitive() && e.getAsJsonPrimitive().isString() && !e.getAsString().isBlank();
    }

    static String str(JsonObject obj, String key) {
        check(text(obj.get(key)), "invalid " + key);
        return obj.get(key).getAsString();
    }

    static int number(JsonElement e, String error) {
        check(e != null && e.isJsonPrimitive() && e.getAsJsonPrimitive().isNumber(), error);
        try { return Integer.parseInt(e.getAsString()); }
        catch (NumberFormatException ex) { throw new IllegalArgumentException(error); }
    }

    static JsonElement sorted(JsonElement value) {
        if (value.isJsonObject()) {
            var result = new JsonObject();
            var obj = value.getAsJsonObject();
            for (String key : new TreeSet<>(obj.keySet())) result.add(key, sorted(obj.get(key)));
            return result;
        }
        if (value.isJsonArray()) {
            var array = new JsonArray();
            value.getAsJsonArray().forEach(x -> array.add(sorted(x)));
            return array;
        }
        return value;
    }

    static String hash(String value) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException ex) { throw new AssertionError(ex); }
    }

    static String digest(JsonElement value) { return hash(GSON.toJson(sorted(value))); }
}
