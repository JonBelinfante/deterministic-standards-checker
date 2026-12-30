// java-kind: library

package com.example;

public class AssignmentOfSwitchExpression {
    String name(int code) {
        String label;
        label = switch (code) {
            case 1 -> "one";
            case 2 -> "two";
            default -> "many";
        };
        return label;
    }
}
