// java-kind: library

package com.example;

import java.util.Map;

public class ConstructorMapOfEntries {
    private final Map<String, String> index;

    public ConstructorMapOfEntries() {
        this.index = Map.ofEntries(Map.entry("a", "b"));
    }

    public Map<String, String> index() {
        return index;
    }
}
