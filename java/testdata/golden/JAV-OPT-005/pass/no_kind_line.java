package com.example;

import java.util.Map;

public class NoKindLine {
    public boolean has(Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
