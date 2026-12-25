// java-kind: library

package com.example;

/** Holder. */
public class EmptyTypeParameter {
    /**
     * Wraps a value.
     *
     * @param <T>
     * @param value the value
     * @return the value
     */
    public <T> T wrap(T value) {
        return value;
    }
}
