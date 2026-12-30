// java-kind: library

package com.example;

public class QualifiedWildcard {
    private java.util.Optional<?> held;

    public void accept(java.util.Optional<?> value) {
        this.held = value;
    }
}
