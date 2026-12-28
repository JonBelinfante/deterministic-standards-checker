// java-kind: library

package com.example;

public class JavadocLinkAndRealUse {
    private int limit;

    private int helper(int value) {
        return value;
    }

    /**
     * Reads {@link #limit} and calls {@link #helper(int)}.
     */
    int run() {
        return limit + helper(1);
    }
}
