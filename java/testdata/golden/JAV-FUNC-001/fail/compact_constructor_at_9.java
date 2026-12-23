// java-kind: library

package com.example;

public record CompactConstructorAt9(int low, int high) {
    public CompactConstructorAt9 {
        if (low == 1) {
            tally();
        }
        if (low == 2) {
            tally();
        }
        if (low == 3) {
            tally();
        }
        if (low == 4) {
            tally();
        }
        if (low == 5) {
            tally();
        }
        if (low == 6) {
            tally();
        }
        if (low == 7) {
            tally();
        }
        if (low == 8) {
            tally();
        }
    }

    static void tally() {
    }
}
