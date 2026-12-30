// java-kind: library

package com.example;

/**
 * A holder.
 *
 * @param <T> the type
 */
public class TypeJavadocParams<T> {
    /**
     * A point.
     *
     * @param x the x coordinate
     * @param y the y coordinate
     */
    public record Point(int x, int y) {
    }
}
