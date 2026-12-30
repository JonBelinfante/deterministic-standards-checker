// java-kind: library

package com.example;

public class ColonLabelsAt9 {
    void run(int n) {
        switch (n) {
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
        if (n == 4) {
            step();
        }
        if (n == 5) {
            step();
        }
        if (n == 6) {
            step();
        }
        if (n == 7) {
            step();
        }
    }

    void step() {
    }
}
