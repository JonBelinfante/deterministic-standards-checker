// java-kind: library

package com.example;

public class ParameterOverload {
    public void run(Object item) {
        finalize(1);
        finalize(item);
        this.finalize("name", 2);
    }

    protected void finalize(int count) {
    }

    protected void finalize(Object item) {
    }

    protected void finalize(String name, int count) {
    }
}
