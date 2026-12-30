// java-kind: application

package com.example;

import java.util.Map;

public class ApplicationKind {
    public boolean has(Map<String, String> map, String key) {
        return map.get(key) != null;
    }
}
