// java-kind: library

package com.example;

import java.util.Map;

public class TryResource {
    public boolean missing(String key) {
        try (Map<String, String> m = open()) {
            return m.get(key) == null;
        }
    }
}
