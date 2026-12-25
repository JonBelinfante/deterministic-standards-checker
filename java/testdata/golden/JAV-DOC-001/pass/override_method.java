// java-kind: library

package com.example;

/** Holder. */
public class OverrideMethod {
    @Override
    public String toString() {
        return "x";
    }

    @Override
    @SuppressWarnings("unused")
    public int hashCode() {
        return 1;
    }
}
