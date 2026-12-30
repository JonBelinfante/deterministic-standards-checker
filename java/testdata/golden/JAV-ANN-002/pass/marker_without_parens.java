// java-kind: library

package com.example;

import java.util.List;

/** Holder. */
@Deprecated
public class MarkerWithoutParens {
    @Deprecated
    private int count;

    /** Creates. */
    @Deprecated
    public MarkerWithoutParens() {
    }

    /** Runs. */
    @Deprecated
    public void run(@Nullable String name) {
        @Deprecated int local = 0;
    }

    /** Names. */
    public List<@Nullable String> names() {
        return List.of();
    }

    /** Kinds. */
    public enum Kind {
        @Deprecated FIRST
    }

    /** Pair. */
    public record Pair(@Nullable String left, int right) {
    }
}
