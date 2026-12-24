// java-kind: library

package com.example;

import java.util.Map;

public class MapGetNotNull {
    public boolean has(Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
