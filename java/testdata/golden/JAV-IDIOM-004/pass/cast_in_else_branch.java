// java-kind: library

package com.example;

public class CastInElseBranch {
    int measure(Object value) {
        if (value instanceof String) {
            return 1;
        } else {
            return ((String) value).length();
        }
    }
}
