// java-kind: library

package com.example;

public class ColonCase {
    void run(int code) {
        switch (code) {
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
