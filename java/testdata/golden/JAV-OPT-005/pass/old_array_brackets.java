// java-kind: library

package com.example;

import java.util.Map;

public class OldArrayBrackets {
    public boolean has(Map<String, String> m[], String key) {
        return m.get(key) != null;
    }
}
