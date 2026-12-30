// java-kind: library

package com.example;

public class ForUpdate {
    String repeat(String part, int times) {
        int total = 0;
        String text = "";
        for (int round = 0; round < times; round++, text += part) {
            total += round;
        }
        return text + total;
    }
}
