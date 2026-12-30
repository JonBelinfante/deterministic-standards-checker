// java-kind: library

package com.example;

public class TryExistingResource {
    public boolean has(Cache existing, String key) {
        try (existing) {
            return existing.get(key) != null;
        }
    }
}
