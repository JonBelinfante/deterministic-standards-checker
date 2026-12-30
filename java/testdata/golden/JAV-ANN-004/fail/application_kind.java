// java-kind: application

package com.example;

/** Holder. */
public class ApplicationKind {
    /** Starts. */
    public static void main(String[] args) {
    }

    /** Runs. */
    @Secured(roles = {"admin"})
    public void run() {
    }
}
