// java-kind: library

package com.example;

import java.util.Map;

public class FileWideDeclaration {
    public boolean first(Map<String, String> m, String key) {
        return m.containsKey(key);
    }

    public boolean second(Cache m, String key) {
        return m.get(key) != null;
    }
}
