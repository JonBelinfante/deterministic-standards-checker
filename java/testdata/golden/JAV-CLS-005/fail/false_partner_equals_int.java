// java-kind: library

package com.example;

public class FalsePartnerEqualsInt {
    public boolean equals(int x) {
        return x > 0;
    }

    @Override
    public int hashCode() {
        return 1;
    }
}
