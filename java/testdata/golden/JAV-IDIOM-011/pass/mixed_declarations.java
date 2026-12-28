// java-kind: library

package com.example;

public class MixedDeclarations {
    String first(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }

    int second(int times) {
        int text = 0;
        for (int round = 0; round < times; round++) {
            text += round;
        }
        return text;
    }
}
