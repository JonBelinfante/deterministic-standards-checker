// java-kind: library

package com.example;

/** Holder. */
public class NoBraces {
    /** Runs. */
    @Secured("admin")
    @Secured(roles = "admin")
    public void run() {
    }
}
