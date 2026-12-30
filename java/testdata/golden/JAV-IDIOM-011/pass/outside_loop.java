// java-kind: library

package com.example;

public class OutsideLoop {
    String wrap(String part, int times) {
        int total = 0;
        String text = "";
        text += "start";
        for (int round = 0; round < times; round++) {
            total += round;
        }
        text += part;
        return text + total;
    }
}
