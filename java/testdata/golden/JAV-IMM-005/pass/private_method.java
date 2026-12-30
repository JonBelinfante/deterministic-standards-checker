// java-kind: library

package com.example;

import java.util.List;

public class PrivateMethod {
    private final List<String> names;

    public PrivateMethod(List<String> names) {
        this.names = names;
    }

    private List<String> names() {
        return names;
    }
}
