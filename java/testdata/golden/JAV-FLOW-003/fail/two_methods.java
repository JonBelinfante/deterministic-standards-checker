// java-kind: library

package com.example;

public class TwoMethods {
    boolean check(int n) {
        if (n > 0) {
            return true;
        }
        return false;
    }

    boolean verify(int n) {
        if (n < 0) {
            return false;
        }
        return true;
    }
}
