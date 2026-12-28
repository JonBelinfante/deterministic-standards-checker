// java-kind: library

package com.example;

public class UsedThisMethod {
    private int scale() {
        return 1;
    }

    int run() {
        return this.scale();
    }
}
