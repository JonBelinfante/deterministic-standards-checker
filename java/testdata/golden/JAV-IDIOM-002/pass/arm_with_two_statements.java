// java-kind: library

package com.example;

public class ArmWithTwoStatements {
    int pick(int code) {
        switch (code) {
            case 1 -> {
                step();
                return 10;
            }
            default -> {
                return 0;
            }
        }
    }

    void step() {
    }
}
