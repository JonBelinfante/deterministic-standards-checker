// java-kind: library

package com.example;

public class NotParsed {
    int pick(int code) {
        switch (code) {
            case 1 -> {
                return 10
            }
            default -> {
                return 0;
            }
        }
    }
}
