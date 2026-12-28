// java-kind: library

package com.example;

import java.util.List;

/** Holder. */
public class EmptyParensTypeArgument {
    /** Names. */
    public List<@Nullable() String> names() {
        return List.of();
    }
}
