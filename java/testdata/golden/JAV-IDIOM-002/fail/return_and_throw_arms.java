// java-kind: library

package com.example;

public class ReturnAndThrowArms {
    int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            case 2 -> {
                return 20;
            }
            default -> throw new IllegalArgumentException();
        }
    }
}
