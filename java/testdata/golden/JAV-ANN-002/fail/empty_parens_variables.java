// java-kind: library

package com.example;

/** Holder. */
public class EmptyParensVariables {
    @Deprecated()
    private int count;

    /** Runs. */
    public void run(@Nullable() String name) {
        @Deprecated() int local = 0;
    }
}
