// java-kind: library

package com.example;

import java.util.Optional;

public class LocalVariable {
    public String describe(String name) {
        Optional<String> value = Optional.ofNullable(name);
        return value.orElse("none");
    }
}
