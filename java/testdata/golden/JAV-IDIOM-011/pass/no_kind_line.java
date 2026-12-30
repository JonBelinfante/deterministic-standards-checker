package com.example;

public class NoKindLine {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
        }
        return text;
    }
}
