// java-kind: library

package com.example;

import java.util.Map;

public class ValueReadFirst {
    public boolean has(Map<String, String> map, String key) {
        String value = map.get(key);
        return value != null;
    }
}
