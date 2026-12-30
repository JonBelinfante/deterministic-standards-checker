// java-kind: library

package com.example;

public class OtherTypeCast {
    int measure(Object value) {
        if (value instanceof Number) {
            return ((Integer) value).intValue();
        }
        return 0;
    }
}
