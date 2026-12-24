// java-kind: library

package com.example;

import java.util.Map;

public class ThisFieldMap {
    private Map<String, String> cache;

    public boolean has(String key) {
        return this.cache.get(key) != null;
    }
}
