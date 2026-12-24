// java-kind: library

package com.example;

public class NoImport {
    private final List<String> names;

    public NoImport(List<String> names) {
        this.names = names;
    }

    public List<String> names() {
        return names;
    }
}
