// java-kind: library

package com.example;

public class NoOverridePair {
    public boolean equals(Object other) {
        return other != null;
    }

    public int hashCode() {
        return 1;
    }
}
