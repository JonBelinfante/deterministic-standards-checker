// java-kind: library

package com.example;

import java.util.List;
import java.util.Optional;

public class TypeArgument {
    private final List<Optional<String>> names = List.of();

    public void accept(List<Optional<String>> values) {
    }

    public List<Optional<String>> names() {
        return names;
    }
}
