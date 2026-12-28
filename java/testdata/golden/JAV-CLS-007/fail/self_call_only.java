// java-kind: library

package com.example;

public class SelfCallOnly {
    private int countdown(int n) {
        if (n == 0) {
            return 0;
        }
        return countdown(n - 1);
    }

    int run() {
        return 0;
    }
}
