// java-kind: library

package com.example;

public class ReturnSwitchExpression {
    int pick(int code) {
        return switch (code) {
            case 1 -> 10;
            case 2 -> 20;
            default -> 0;
        };
    }
}
