// java-kind: library

package com.example;

public class PartnerInSuperclass extends Base {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }
}

class Base {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return 1;
    }
}
