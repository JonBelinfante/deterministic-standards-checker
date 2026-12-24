// java-kind: library

package com.example;

import java.util.Map;

public class ConstructorMapOf {
    private final Map<String, String> index;

    public ConstructorMapOf() {
        this.index = Map.of("a", "b");
    }

    public Map<String, String> index() {
        return index;
    }
}
