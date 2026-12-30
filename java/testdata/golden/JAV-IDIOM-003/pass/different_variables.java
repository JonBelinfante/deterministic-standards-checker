// java-kind: library

package com.example;

public class DifferentVariables {
    String name(int code) {
        String first = "";
        String second = "";
        switch (code) {
            case 1 -> first = "one";
            case 2 -> second = "two";
            default -> first = "many";
        }
        return first + second;
    }
}
