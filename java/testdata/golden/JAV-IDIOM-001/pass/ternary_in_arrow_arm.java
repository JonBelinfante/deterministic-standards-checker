// java-kind: library

package com.example;

public class TernaryInArrowArm {
    int pick(int code, boolean ready) {
        return switch (code) {
            case 1 -> ready ? 10 : 20;
            default -> 0;
        };
    }
}
