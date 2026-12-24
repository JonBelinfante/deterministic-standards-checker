// java-kind: library

package com.example;

public class NotParsed {
    int measure(Object value) {
        if (value instanceof String) {
            return ((String) value).length();
        }
        return 0;
    }

    int count() {
        return 1
    }
}
