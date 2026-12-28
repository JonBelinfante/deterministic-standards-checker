// java-kind: library

package com.example;

public class TwoDeclarators {
    String repeat(String part, int times) {
        String first = "", second = "";
        for (int round = 0; round < times; round++) {
            second += part;
        }
        return first + second;
    }
}
