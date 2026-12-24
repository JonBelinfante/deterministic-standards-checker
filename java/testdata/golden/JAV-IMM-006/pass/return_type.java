// java-kind: library

package com.example;

import java.util.Optional;

public class ReturnType {
    private final String name;

    public ReturnType(String name) {
        this.name = name;
    }

    public Optional<String> name() {
        return Optional.ofNullable(name);
    }
}
