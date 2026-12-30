// java-kind: library

package com.example;

public class MapNotImported {
    public boolean has(Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
