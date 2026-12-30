// java-kind: library

package com.example;

public class EqualsExempt {
    private int low;
    private int high;

    @Override
    public boolean equals(Object other) {
        if (other == this) {
            return true;
        }
        if (!(other instanceof EqualsExempt)) {
            return false;
        }
        EqualsExempt that = (EqualsExempt) other;
        if (that.low != low) {
            return false;
        }
        if (that.high != high) {
            return false;
        }
        return true;
    }

    @Override
    public int hashCode() {
        return low;
    }
}
