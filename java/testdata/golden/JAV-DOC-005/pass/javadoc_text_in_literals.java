// java-kind: library

package com.example;

/** Holder. */
public class JavadocTextInLiterals {
    private final String text = "/** not a comment */";
    private final String block = """
        /** not a comment */
        """;

    // /** also not a comment */
    /* /** nor this */
    /** Runs. */
    public void run() {
    }
}
