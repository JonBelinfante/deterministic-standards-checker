// java-kind: library

package com.example;

public final class PublicPackageConstructor {
    private final String name;
    private final int count;

    PublicPackageConstructor(String name, int count) {
        this.name = name;
        this.count = count;
    }

    public String name() {
        return name;
    }

    public int count() {
        return count;
    }
}
