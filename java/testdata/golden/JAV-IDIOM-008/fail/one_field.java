// java-kind: library

package com.example;

public final class OneField {
    private final String name;

    public OneField(String name) {
        this.name = name;
    }

    public String name() {
        return name;
    }
}
