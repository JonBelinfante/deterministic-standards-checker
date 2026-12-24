// java-kind: application

package com.example;

public class ApplicationKind {
    int measure(Object value) {
        if (value instanceof String) {
            return ((String) value).length();
        }
        return 0;
    }
}
