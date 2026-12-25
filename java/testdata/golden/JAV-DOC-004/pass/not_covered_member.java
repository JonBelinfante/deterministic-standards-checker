// java-kind: library

package com.example;

/** Holder. */
public class NotCoveredMember {
    /** Counts. */
    private int count() {
        return 1;
    }

    /** Names. */
    String name() {
        return "x";
    }

    /** Hidden. */
    private static class Hidden {
        /** Sizes. */
        public int size() {
            return 1;
        }
    }
}
