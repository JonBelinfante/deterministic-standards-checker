// java-kind: library

package com.example;

import java.util.Optional;

public class ModifierBeforeType {
    @Deprecated
    private final Optional<String> name = Optional.empty();
}
