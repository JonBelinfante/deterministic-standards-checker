// java-kind: library

package com.example;

public class ColonAssignments {
    String name(int code) {
        String label;
        switch (code) {
            case 1:
                label = "one";
                break;
            default:
                label = "many";
                break;
        }
        return label;
    }
}
