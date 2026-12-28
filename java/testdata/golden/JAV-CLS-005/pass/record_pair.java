// java-kind: library

package com.example;

public record RecordPair(int id) {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return 1;
    }
}
