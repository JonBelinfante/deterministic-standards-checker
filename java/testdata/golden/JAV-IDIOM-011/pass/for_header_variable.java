// java-kind: library

package com.example;

public class ForHeaderVariable {
    private String text = "";

    void repeat(String part, int times) {
        for (String text = ""; text.length() < times;) {
            text += part;
        }
    }
}
