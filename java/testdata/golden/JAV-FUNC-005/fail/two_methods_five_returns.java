// java-kind: library

package com.example;

public class TwoMethodsFiveReturns {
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

    String name(int n) {
        if (n == 1) {
            return "first";
        }
        if (n == 2) {
            return "second";
        }
        if (n == 3) {
            return "third";
        }
        if (n == 4) {
            return "fourth";
        }
        return "later";
    }
}
