// java-kind: library

package com.example;

/** Holder. */
public interface DefaultMethodBody {
    /** Roles. */
    default String[] roles() {
        return new String[] {"admin"};
    }

    /** Runs. */
    default void run() {
        roles();
    }
}
