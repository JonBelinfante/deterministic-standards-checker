// java-kind: library

package com.example;

/** Holder. */
public class SuppressFbWarningsJustification {
    /** Runs. */
    @SuppressFBWarnings(value = "EI_EXPOSE_REP", justification = "needed")
    public void run() {
    }
}
