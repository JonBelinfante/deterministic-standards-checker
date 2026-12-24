// java-kind: library

package com.example;

public class DeclaredMapClass {
    public boolean has(Map map, String key) {
        return map.get(key) != null;
    }

    static class Map {
        Object get(String key) {
            return key;
        }
    }
}
