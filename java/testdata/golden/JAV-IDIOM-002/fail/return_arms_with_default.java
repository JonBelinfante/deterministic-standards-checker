// java-kind: library

package com.example;

public class ReturnArmsWithDefault {
    int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10;
            }
            case 2 -> {
                return 20;
            }
            default -> {
                return 0;
            }
        }
    }
}
