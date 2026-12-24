// java-kind: library

package com.example;

public class TwoMethods {
    int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            default -> {
                return 0;
            }
        }
    }

    int rank(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            default -> {
                return 0;
            }
        }
    }
}
