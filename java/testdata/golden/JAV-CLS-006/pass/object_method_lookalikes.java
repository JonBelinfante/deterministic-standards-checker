// java-kind: library

package com.example;

public class ObjectMethodLookalikes {
    public boolean equals(ObjectMethodLookalikes other) {
        return other != null;
    }

    public boolean equals(Object first, Object second) {
        return first == second;
    }

    public int hashCode(int seed) {
        return seed;
    }

    public String toString(String prefix) {
        return prefix;
    }
}
