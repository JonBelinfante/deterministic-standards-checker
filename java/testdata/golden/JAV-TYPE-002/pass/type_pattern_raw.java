// java-kind: library

package com.example;

import java.util.List;

public class TypePatternRaw {
    boolean check(Object value) {
        return value instanceof List items;
    }

    int size(Object value) {
        return switch (value) {
            case List names -> 1;
            default -> 0;
        };
    }
}
