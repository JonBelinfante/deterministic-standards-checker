package com.example;

public class NoKindLine {
    int measure(Object value) {
        if (value instanceof String) {
            return ((String) value).length();
        }
        return 0;
    }
}
