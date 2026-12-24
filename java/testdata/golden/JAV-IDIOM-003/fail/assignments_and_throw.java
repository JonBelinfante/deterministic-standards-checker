// java-kind: library

package com.example;

public class AssignmentsAndThrow {
    String name(int code) {
        String label;
        switch (code) {
            case 1 -> label = "one";
            case 2 -> label = "two";
            default -> throw new IllegalArgumentException();
        }
        return label;
    }
}
