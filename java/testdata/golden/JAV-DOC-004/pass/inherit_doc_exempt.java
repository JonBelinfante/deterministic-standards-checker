// java-kind: library

package com.example;

/** Holder. */
public class InheritDocExempt {
    /** {@inheritDoc} */
    public int count() {
        return 1;
    }

    /**
     * Counts the items. {@inheritDoc}
     */
    public String name() {
        return "x";
    }
}
