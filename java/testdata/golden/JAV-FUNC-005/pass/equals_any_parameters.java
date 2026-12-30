// java-kind: library

package com.example;

public class EqualsAnyParameters {
    private int low;
    private int high;

    public boolean equals(int value) {
        if (value < 0) {
            return false;
        }
        if (value == low) {
            return true;
        }
        if (value == high) {
            return true;
        }
        if (value > high) {
            return false;
        }
        return value > low;
    }
}
