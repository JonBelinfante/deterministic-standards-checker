// java-kind: library

package com.example;

public class NonLiteralReturn {
    boolean check(int n) {
        if (n > 0) {
            return true;
        }
        return n < -1;
    }
}
