// java-kind: library

package com.example;

public class QualifiedMap {
    public boolean has(java.util.Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
