// java-kind: library

package com.example;

public class TwoNestedOperands {
    int pick(boolean ready, boolean late, boolean early) {
        return ready ? (late ? 1 : 2) : (early ? 3 : 4);
    }
}
