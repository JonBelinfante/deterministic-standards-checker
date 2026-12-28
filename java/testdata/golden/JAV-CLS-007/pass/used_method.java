// java-kind: library

package com.example;

public class UsedMethod {
    private int scale() {
        return 1;
    }

    int run() {
        return scale();
    }
}
