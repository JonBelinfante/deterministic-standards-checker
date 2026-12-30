// java-kind: library

package com.example;

/** A point. */
public record CompactConstructorMissing(int x, int y) {
    /**
     * Checks the point.
     *
     * @param x the x coordinate
     */
    public CompactConstructorMissing {
    }
}
