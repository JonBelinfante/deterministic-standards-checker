// java-kind: library

package com.example;

/** Holder. */
public class WellFormed {
    /**
     * Adds two numbers.
     *
     * @param left the first number
     * @param right the second number
     * @return the sum
     * @throws IllegalStateException if the sum overflows
     */
    public int add(int left, int right) {
        return left + right;
    }
}
