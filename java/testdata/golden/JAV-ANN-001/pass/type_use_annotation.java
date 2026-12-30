// java-kind: library

package com.example;

import java.util.List;

/** Holder. */
public class TypeUseAnnotation {
    /** Names. */
    public List<@Nullable String> names() {
        return List.of();
    }

    /** Ids. */
    public List<@Nullable String> ids(List<@Nullable String> other) {
        return other;
    }
}
