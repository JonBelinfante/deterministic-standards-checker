// java-kind: library

package com.example;

import java.util.Map;

public class ReceiverNotAVariable {
    public boolean has(String key) {
        return loadMap().get(key) != null;
    }

    private Map<String, String> loadMap() {
        return Map.of();
    }
}
