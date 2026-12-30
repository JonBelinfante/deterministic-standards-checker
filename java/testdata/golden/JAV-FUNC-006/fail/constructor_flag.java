// java-kind: library

package com.example;

public class ConstructorFlag {
    ConstructorFlag(boolean compact) {
        if (compact) {
            step();
        }
    }

    void step() {
    }
}
