// java-kind: library

package com.example;

/** Holder. */
public class TextNotAnnotation {
    /**
     * Runs; {@code @Named(value = "run")} is only text here.
     */
    public void run() {
        String text = "@Named(value = 1)";
        // @Named(value = 1)
    }
}
