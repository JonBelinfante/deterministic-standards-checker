// java-kind: library

package com.example;

import java.util.List;

public class PackagePrivateMethod {
    private final List<String> names;

    public PackagePrivateMethod(List<String> names) {
        this.names = names;
    }

    List<String> names() {
        return names;
    }
}
