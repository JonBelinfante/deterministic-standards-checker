// java-kind: library

package com.example;

public class TwoSwitches {
    String name(int code, int mode) {
        String label;
        String kind;
        switch (code) {
            case 1 -> label = "one";
            default -> label = "many";
        }
        switch (mode) {
            case 1 -> kind = "one";
            default -> kind = "many";
        }
        return label + kind;
    }
}
