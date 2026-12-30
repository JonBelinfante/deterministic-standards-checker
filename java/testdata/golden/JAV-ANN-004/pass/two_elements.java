// java-kind: library

package com.example;

/** Holder. */
public class TwoElements {
    /** Runs. */
    @Secured(roles = {"admin", "staff"})
    @Target({ElementType.TYPE, ElementType.METHOD})
    @Outer({@Inner("a"), @Inner("b")})
    public void run() {
    }
}
