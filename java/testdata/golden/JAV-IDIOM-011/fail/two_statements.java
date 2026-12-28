// java-kind: library

package com.example;

public class TwoStatements {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            text += part;
            text += "-";
        }
        return text;
    }
}
