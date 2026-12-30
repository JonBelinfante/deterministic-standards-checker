// java-kind: library

package com.example;

import java.util.Map;

public class NotComparedWithNull {
    public boolean empty(Map<String, String> map, String key) {
        return map.get(key).isEmpty();
    }

    public boolean same(Map<String, String> map, String key, String other) {
        return map.get(key) == other;
    }

    public boolean named(Map<String, Person> map, String key) {
        return map.get(key).name() != null;
    }
}
