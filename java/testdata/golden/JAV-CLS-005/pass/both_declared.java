// java-kind: library

package com.example;

public class BothDeclared {
    private final int id = 1;

    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return id;
    }
}
