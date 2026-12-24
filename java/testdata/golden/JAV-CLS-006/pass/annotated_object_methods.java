// java-kind: library

package com.example;

public class AnnotatedObjectMethods {
    @Override
    public boolean equals(Object other) {
        return other != null;
    }

    @Override
    public int hashCode() {
        return 1;
    }

    @Override
    public String toString() {
        return "";
    }
}
