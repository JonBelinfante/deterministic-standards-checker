// java-kind: library

package com.example;

public class CastInIfBody {
    int measure(Object value) {
        if (value instanceof String) {
            return ((String) value).length();
        }
        return 0;
    }
}
