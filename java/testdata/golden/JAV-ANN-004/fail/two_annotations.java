// java-kind: library

package com.example;

/** Holder. */
public class TwoAnnotations {
    /** Runs. */
    @Secured(roles = {"admin"})
    @Task(groups = {"staff"})
    public void run() {
    }
}
