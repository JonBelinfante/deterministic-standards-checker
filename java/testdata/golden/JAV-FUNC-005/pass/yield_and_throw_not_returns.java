// java-kind: library

package com.example;

public class YieldAndThrowNotReturns {
    String describe(int n) {
        String size = switch (n) {
            case 0 -> {
                yield "none";
            }
            default -> {
                yield "some";
            }
        };
        if (n < 0) {
            throw new IllegalArgumentException("negative");
        }
        if (n == 1) {
            return size;
        }
        if (n == 2) {
            return "two";
        }
        if (n == 3) {
            return "three";
        }
        return "many";
    }
}
