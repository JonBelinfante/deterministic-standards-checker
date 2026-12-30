// java-kind: library

package com.example;

public class HashCodeFirst {
    @Override
    public int hashCode() {
        return 1;
    }

    @Override
    public boolean equals(Object other) {
        return other != null;
    }
}
