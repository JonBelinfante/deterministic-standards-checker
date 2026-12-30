// java-kind: library

package com.example;

public class TwoSwitches {
    void run(int code, int mode) {
        switch (code) {
            case 1:
                step();
                break;
            default:
                step();
        }
        switch (mode) {
            case 1:
                step();
                break;
            default:
                step();
        }
    }

    void step() {
    }
}
