// java-kind: library

package com.example;

public class ColonSwitchExpression {
    int pick(int code) {
        int size = switch (code) {
            case 1:
                yield 10;
            default:
                yield 0;
        };
        return size;
    }
}
