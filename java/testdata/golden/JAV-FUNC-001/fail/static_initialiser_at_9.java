// java-kind: library

package com.example;

public class StaticInitialiserAt9 {
    static {
        int count = 0;
        if (count == 1) {
            tally();
        }
        if (count == 2) {
            tally();
        }
        if (count == 3) {
            tally();
        }
        if (count == 4) {
            tally();
        }
        if (count == 5) {
            tally();
        }
        if (count == 6) {
            tally();
        }
        if (count == 7) {
            tally();
        }
        if (count == 8) {
            tally();
        }
    }

    static void tally() {
    }
}
