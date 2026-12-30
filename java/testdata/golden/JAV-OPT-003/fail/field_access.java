// java-kind: library

package com.example;

public class FieldAccess {
    private String name;

    public String ownName(String fallback) {
        return this.name != null ? this.name : fallback;
    }

    public String otherName(FieldAccess other, String fallback) {
        return other.name == null ? fallback : other.name;
    }
}
