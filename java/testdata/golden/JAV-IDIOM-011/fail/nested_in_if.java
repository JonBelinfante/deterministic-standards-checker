// java-kind: library

package com.example;

public class NestedInIf {
    String repeat(String part, int times) {
        String text = "";
        for (int round = 0; round < times; round++) {
            if (round > 0) {
                text += part;
            }
        }
        return text;
    }
}
