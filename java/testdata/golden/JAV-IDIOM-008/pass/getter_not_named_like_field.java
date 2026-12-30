// java-kind: library

package com.example;

public final class GetterNotNamedLikeField {
    private final String name;
    private final int count;

    public GetterNotNamedLikeField(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String getName() {
        return name;
    }

    public int getCount() {
        return count;
    }
}
