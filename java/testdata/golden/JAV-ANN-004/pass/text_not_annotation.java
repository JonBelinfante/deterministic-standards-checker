// java-kind: library

package com.example;

/** Holder. */
public class TextNotAnnotation {
    /**
     * Runs; {@code @Secured({"admin"})} is only text here.
     */
    public void run() {
        String text = "@Secured({\"admin\"})";
        // @Secured({"admin"})
    }
}
