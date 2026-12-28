// java-kind: library

package com.example;

/** Holder. */
public class ValueOnVariables {
    @Named(value = "count")
    private int count;

    /** Runs. */
    public void run(@Named(value = "name") String name) {
        @Named(value = "local") int local = 0;
    }
}
