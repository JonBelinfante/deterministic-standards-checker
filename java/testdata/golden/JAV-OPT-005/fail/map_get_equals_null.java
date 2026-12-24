// java-kind: library

package com.example;

import java.util.Map;

public class MapGetEqualsNull {
    public boolean missing(Map<String, String> map, String key) {
        return map.get(key) == null;
    }
}
