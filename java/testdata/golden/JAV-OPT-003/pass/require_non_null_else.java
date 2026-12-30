// java-kind: library

package com.example;

import java.util.Objects;
import java.util.Optional;

public class RequireNonNullElse {
    public String pick(String name, String fallback) {
        return Objects.requireNonNullElse(name, fallback);
    }

    public String pickAgain(String name, String fallback) {
        return Optional.ofNullable(name).orElse(fallback);
    }
}
