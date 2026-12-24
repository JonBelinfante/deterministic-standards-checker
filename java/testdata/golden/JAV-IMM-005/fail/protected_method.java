// java-kind: library

package com.example;

import java.util.List;

public class ProtectedMethod {
    private final List<String> names;

    public ProtectedMethod(List<String> names) {
        this.names = names;
    }

    protected List<String> names() {
        return names;
    }
}
