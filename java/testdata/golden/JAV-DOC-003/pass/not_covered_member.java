// java-kind: library

package com.example;

/** Holder. */
public class NotCoveredMember {
    /** Sets. */
    private void set(int value) {
    }

    /** Resets. */
    void reset(int value) {
    }

    /** Hidden. */
    private static class Hidden {
        /** Runs. */
        public void run(int value) {
        }
    }
}
