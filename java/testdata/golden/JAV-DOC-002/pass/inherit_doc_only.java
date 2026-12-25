// java-kind: library

package com.example;

/** Holder. */
public class InheritDocOnly {
    /** {@inheritDoc} */
    @Override
    public String toString() {
        return "x";
    }

    /**
     * {@inheritDoc}
     */
    @Override
    public int hashCode() {
        return 1;
    }
}
