// java-kind: library

package com.example;

public class NotParsed {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }

    int count() {
        return 1
    }
}
