// java-kind: library

package com.example;

import java.util.Map;

public class AfterExistingResource {
    public boolean missing(Cache existing, String key) {
        try (existing; Map<String, String> m = open()) {
            return m.get(key) == null;
        }
    }
}
