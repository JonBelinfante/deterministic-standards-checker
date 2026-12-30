// java-kind: library

package com.example;

public class FalsePartnerHashCodeInt {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    public int hashCode(int seed) {
        return seed;
    }
}
