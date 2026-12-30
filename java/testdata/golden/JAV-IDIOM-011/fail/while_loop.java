// java-kind: library

package com.example;

public class WhileLoop {
    String repeat(String part, int times) {
        String text = "";
        int round = 0;
        while (round < times) {
            text += part;
            round++;
        }
        return text;
    }
}
