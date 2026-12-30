// java-kind: library

package com.example;

import java.util.Map;

public class FieldMap {
    private Map<String, String> cache;

    public boolean has(String key) {
        return cache.get(key) != null;
    }
}
