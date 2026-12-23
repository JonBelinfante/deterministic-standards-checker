// java-kind: library

package com.example;

public class EqualsHashCodeToString {
    public boolean equals(Object other) {
        return other == this;
    }

    public int hashCode() {
        return 1;
    }

    public String toString() {
        return "EqualsHashCodeToString";
    }
}
