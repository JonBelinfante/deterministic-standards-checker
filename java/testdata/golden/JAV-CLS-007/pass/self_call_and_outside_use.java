// java-kind: library

package com.example;

public class SelfCallAndOutsideUse {
    private int countdown(int n) {
        if (n == 0) {
            return 0;
        }
        return countdown(n - 1);
    }

    int run() {
        return countdown(3);
    }
}
