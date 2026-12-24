// java-kind: library

package com.example;

public class ManyColonLabels {
    void run(int code) {
        switch (code) {
            case 1:
            case 2:
                step();
                break;
            case 3:
                step();
                break;
            default:
                step();
                break;
        }
    }

    void step() {
    }
}
