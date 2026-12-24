// java-kind: library

package com.example;

public class NestedReturnsCount {
    String describe(int[] values) {
        for (int value : values) {
            if (value == 0) {
                return "zero";
            }
        }
        while (values.length > 3) {
            return "long";
        }
        switch (values.length) {
            case 1 -> {
                return "one";
            }
            default -> {
                step();
            }
        }
        synchronized (this) {
            if (values.length == 2) {
                return "two";
            }
        }
        try {
            return "other";
        } finally {
            step();
        }
    }

    void step() {
    }
}
