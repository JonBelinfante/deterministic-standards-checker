// java-kind: library

package com.example;

import java.util.HashMap;
import java.util.Map;

public class LocalMap {
    public boolean has(String key) {
        Map<String, String> map = new HashMap<>();
        return map.get(key) != null;
    }
}
