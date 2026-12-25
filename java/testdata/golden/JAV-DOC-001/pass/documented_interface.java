// java-kind: library

package com.example;

/** Holder. */
public interface DocumentedInterface {
    /** The limit. */
    int LIMIT = 5;

    /** Runs. */
    void run();

    /** Runs by default. */
    default void walk() {
    }

    /** Inner. */
    class Inner {
    }
}
