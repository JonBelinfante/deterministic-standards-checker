// java-kind: library

package com.example;

public class DoLoop {
    String repeat(String part, int times) {
        String text = "";
        int round = 0;
        do {
            text += part;
            round++;
        } while (round < times);
        return text;
    }
}
