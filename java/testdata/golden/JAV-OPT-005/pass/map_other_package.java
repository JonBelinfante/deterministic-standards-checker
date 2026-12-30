// java-kind: library

package com.example;

import com.example.util.Map;

public class MapOtherPackage {
    public boolean has(Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
