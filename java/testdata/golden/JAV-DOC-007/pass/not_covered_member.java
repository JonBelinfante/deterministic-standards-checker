// java-kind: library

package com.example;

/** Holder. */
public class NotCoveredMember {
    /** Reads. */
    private void read() throws InterruptedException {
    }

    /** Writes. */
    void write() throws InterruptedException {
    }

    /** Hidden. */
    private static class Hidden {
        /** Waits. */
        public void waitForSignal() throws InterruptedException {
        }
    }
}
