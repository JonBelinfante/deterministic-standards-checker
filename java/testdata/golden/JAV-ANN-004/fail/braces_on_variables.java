// java-kind: library

package com.example;

/** Holder. */
public class BracesOnVariables {
    @Secured({"count"})
    private int count;

    /** Runs. */
    public void run(@Secured({"name"}) String name) {
        @Secured({"local"}) int local = 0;
    }
}
