// java-kind: library

package com.example;

public class InstanceofWithBinding {
    int measure(Object value) {
        if (value instanceof String text) {
            return text.length();
        }
        return 0;
    }
}
