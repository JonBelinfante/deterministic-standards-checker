// java-kind: library

package com.example;

public class ThisAndPlainField {
    private String label;

    void update(int code) {
        switch (code) {
            case 1 -> this.label = "one";
            case 2 -> label = "two";
            default -> this.label = "many";
        }
    }
}
