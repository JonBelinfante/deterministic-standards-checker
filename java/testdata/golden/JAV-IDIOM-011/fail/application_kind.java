// java-kind: application

package com.example;

public class ApplicationKind {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }
}
