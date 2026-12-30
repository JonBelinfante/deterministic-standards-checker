// java-kind: library

package com.example;

/** Holder. */
public class TwoFaultyOneFinding {
    /** Runs. */
    @Secured(roles = {"admin"}, groups = {"staff"})
    public void run() {
    }
}
