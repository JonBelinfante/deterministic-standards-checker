// java-kind: library

package com.example;

/** Holder. */
public class TypeParameterTag {
    /**
     * Wraps a value.
     *
     * @param <T> the type
     * @param value the value
     * @return the value
     */
    public <T> T wrap(T value) {
        return value;
    }

    /**
     * Picks the first.
     *
     * @param first the first
     * @param second the second
     * @param <T> the type
     * @return the first
     */
    public <T> T pick(T first, T second) {
        return first;
    }

    /**
     * Runs.
     *
     * @param <T> the type
     */
    public <T> void run() {
    }
}
