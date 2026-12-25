// java-kind: library

package com.example;

/** Holder. */
public interface InterfacePrivateMethod {
    /** Runs. */
    default void run() {
        helper();
    }

    private void helper() {
    }
}
