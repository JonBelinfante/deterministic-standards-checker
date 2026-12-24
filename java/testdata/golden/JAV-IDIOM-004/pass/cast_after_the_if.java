// java-kind: library

package com.example;

public class CastAfterTheIf {
    int measure(Object value) {
        boolean seen = false;
        if (value instanceof String) {
            seen = true;
        }
        return seen ? ((String) value).length() : 0;
    }
}
