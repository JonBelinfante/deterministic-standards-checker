// java-kind: library

package com.example;

import java.util.Map;

public class ContainsKey {
    public boolean has(Map<String, String> map, String key) {
        return map.containsKey(key);
    }

    public String valueOrEmpty(Map<String, String> map, String key) {
        return map.getOrDefault(key, "");
    }

    public String valueComputed(Map<String, String> map, String key) {
        return map.computeIfAbsent(key, name -> name.trim());
    }
}
