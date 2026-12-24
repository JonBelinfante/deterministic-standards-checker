// java-kind: library

package com.example;

public class NoParametersMethod {
    Runnable make() {
        return () -> step();
    }

    void step() {
    }
}
