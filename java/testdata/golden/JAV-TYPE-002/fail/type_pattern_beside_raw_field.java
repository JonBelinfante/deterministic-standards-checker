// java-kind: library

package com.example;

import java.util.List;

public class TypePatternBesideRawField {
    private List names;

    boolean check(Object value) {
        return value instanceof List items;
    }

    int size(Object value) {
        return switch (value) {
            case List others -> 1;
            default -> 0;
        };
    }
}
