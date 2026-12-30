// java-kind: library

package com.example;

public class TwoBadOperands {
    public String run(String first, String second, int count) {
        return String.format("a " + first + " b " + second, count);
    }
}
