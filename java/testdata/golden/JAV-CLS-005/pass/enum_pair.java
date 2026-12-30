// java-kind: library

package com.example;

public enum EnumPair {
    FIRST;

    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return 1;
    }
}
