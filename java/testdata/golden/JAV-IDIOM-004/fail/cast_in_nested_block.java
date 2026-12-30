// java-kind: library

package com.example;

public class CastInNestedBlock {
    int measure(Object value) {
        int total = 0;
        if (value instanceof String) {
            for (int index = 0; index < 3; index++) {
                total += ((String) value).length();
            }
        }
        return total;
    }
}
