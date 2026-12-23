// java-kind: library

package com.example;

public class PrimitiveSelectorSwitch {
    String name(long count) {
        return switch (count) {
            case 1L -> "one";
            default -> "many";
        };
    }
}
