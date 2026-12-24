// java-kind: library

package com.example;

public class ReturnFalseThenTrue {
    boolean check(int n) {
        if (n > 0) {
            return false;
        }
        return true;
    }
}
