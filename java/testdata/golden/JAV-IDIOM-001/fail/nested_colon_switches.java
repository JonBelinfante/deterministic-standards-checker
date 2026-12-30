// java-kind: library

package com.example;

public class NestedColonSwitches {
    void run(int code, int mode) {
        switch (code) {
            case 1:
                switch (mode) {
                    case 1:
                        step();
                        break;
                    default:
                        step();
                }
                break;
            default:
                step();
        }
    }

    void step() {
    }
}
