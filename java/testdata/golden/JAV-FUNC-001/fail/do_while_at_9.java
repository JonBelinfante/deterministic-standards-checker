// java-kind: library

package com.example;

public class DoWhileAt9 {
    void spin(int n) {
        do {
            if (n == 1) {
                step();
            }
            if (n == 2) {
                step();
            }
            if (n == 3) {
                step();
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
            n = n - 1;
        } while (n > 0);
    }

    void step() {
    }
}
