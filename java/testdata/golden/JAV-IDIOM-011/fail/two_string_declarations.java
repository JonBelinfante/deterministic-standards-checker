// java-kind: library

package com.example;

public class TwoStringDeclarations {
    String first(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }

    String second(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }
}
