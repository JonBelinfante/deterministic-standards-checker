// java-kind: library

package com.example;

public class FalsePartnerEqualsOtherType {
    @Override
    public int hashCode() {
        return 1;
    }

    public boolean equals(FalsePartnerEqualsOtherType other) {
        return other != null;
    }
}
