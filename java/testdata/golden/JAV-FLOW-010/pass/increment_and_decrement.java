// java-kind: library

package com.example;

public abstract class IncrementAndDecrement {
    abstract void step();

    void run(int n, int total) {
        if (n++ < 3) {
            step();
        }
        while (--n > 0) {
            step();
        }
        if (total-- > 0 && ++n < 5) {
            step();
        }
        do {
            step();
        } while (n-- != 0);
    }
}
