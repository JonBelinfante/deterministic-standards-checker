// java-kind: library

package com.example;

final class PackageClassPrivateConstructor {
    private final String name;
    private final int count;

    private PackageClassPrivateConstructor(String name, int count) {
        this.name = name;
        this.count = count;
    }

    static PackageClassPrivateConstructor of(String name, int count) {
        return new PackageClassPrivateConstructor(name, count);
    }

    String name() {
        return name;
    }

    int count() {
        return count;
    }
}
