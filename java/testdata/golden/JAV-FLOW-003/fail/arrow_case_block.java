// java-kind: library

package com.example;

public class ArrowCaseBlock {
    boolean check(int n, boolean ready) {
        switch (n) {
            case 1 -> {
                if (ready) {
                    return true;
                }
                return false;
            }
            default -> {
                return ready;
            }
        }
    }
}
