// java-kind: library

package com.example;

/** Holder. */
public class TextNotAnnotation {
    // The @SuppressWarnings annotation is banned here.
    private final String name = "@SuppressWarnings(\"unchecked\")";

    /** Runs. Use {@code @SuppressFBWarnings} never. */
    public void run() {
    }
}
