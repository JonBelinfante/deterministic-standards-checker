// java-kind: library

package com.example;

public class ColonInsideArrowArm {
    void run(int code, int mode) {
        switch (code) {
            case 1 -> {
                switch (mode) {
                    case 1:
                        step();
                        break;
                    default:
                        step();
                }
            }
            default -> step();
        }
    }

    void step() {
    }
}
