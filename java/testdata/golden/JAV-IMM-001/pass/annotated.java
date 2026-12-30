// java-kind: library

package com.example;

public class Annotated {
    @Deprecated
    private int old = 0;

    @Deprecated(since = "1")
    private String name;

    public Annotated(String name) {
        this.name = name;
    }

    public int old() {
        return old;
    }

    public String name() {
        return name;
    }
}
