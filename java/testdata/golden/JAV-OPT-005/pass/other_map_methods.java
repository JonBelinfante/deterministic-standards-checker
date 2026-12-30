// java-kind: library

package com.example;

import java.util.Map;

public class OtherMapMethods {
    public boolean defaulted(Map<String, String> map, String key) {
        return map.getOrDefault(key, "") != null;
    }

    public boolean replaced(Map<String, String> map, String key, String value) {
        return map.put(key, value) != null;
    }

    public boolean removed(Map<String, String> map, String key) {
        return map.remove(key) != null;
    }
}
