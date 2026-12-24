// java-kind: library

package com.example;

public class AssignmentsWithDefault {
    String name(int code) {
        String label;
        switch (code) {
            case 1 -> label = "one";
            case 2 -> label = "two";
            default -> label = "many";
        }
        return label;
    }
}
