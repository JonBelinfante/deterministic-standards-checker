// java-kind: library

package com.example;

public class FalsePartnerEqualsVarargs {
    public boolean equals(Object... other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return 1;
    }
}
