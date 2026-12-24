// java-kind: library

package com.example;

public class NotParsed {
    String name(int code) {
        String label;
        switch (code) {
            case 1 -> label = "one"
            default -> label = "many";
        }
        return label;
    }
}
