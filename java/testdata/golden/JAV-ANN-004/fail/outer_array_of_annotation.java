// java-kind: library

package com.example;

/** Holder. */
public class OuterArrayOfAnnotation {
    /** Runs. */
    @Outer({@Inner("a")})
    public void run() {
    }
}
