// java-kind: library

package com.example;

public class FiveReturns {
    String describe(int n) {
        if (n == 1) {
            return "one";
        }
        if (n == 2) {
            return "two";
        }
        if (n == 3) {
            return "three";
        }
        if (n == 4) {
            return "four";
        }
        return "many";
    }
}
