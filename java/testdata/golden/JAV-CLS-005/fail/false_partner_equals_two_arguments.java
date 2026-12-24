// java-kind: library

package com.example;

public class FalsePartnerEqualsTwoArguments {
    @Override
    public int hashCode() {
        return 1;
    }

    public boolean equals(Object first, Object second) {
        return first == second;
    }
}
