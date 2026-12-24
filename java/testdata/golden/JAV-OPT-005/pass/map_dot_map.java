// java-kind: library

package com.example;

import java.util.Map;

public class MapDotMap {
    public boolean has(Map.Map m, String key) {
        return m.get(key) != null;
    }
}
