// java-kind: library

package com.example;

public class AllThrowArms {
    int pick(int code) {
        switch (code) {
            case 1 -> throw new IllegalArgumentException();
            default -> throw new IllegalStateException();
        }
    }
}
