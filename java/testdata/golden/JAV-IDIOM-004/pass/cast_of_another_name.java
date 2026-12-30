// java-kind: library

package com.example;

public class CastOfAnotherName {
    int measure(Object value, Object other) {
        if (value instanceof String) {
            return ((String) other).length();
        }
        return 0;
    }
}
