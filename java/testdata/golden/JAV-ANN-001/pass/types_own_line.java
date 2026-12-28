// java-kind: library

package com.example;

/** Holder. */
@Deprecated
public class TypesOwnLine {
    /** Marks. */
    @Deprecated
    public interface Marker {
    }

    /** Kinds. */
    @Deprecated
    public enum Kind {
        FIRST
    }

    /** Pair. */
    @Deprecated
    public record Pair(int left, int right) {
    }

    /** Tag. */
    @Deprecated
    public @interface Tag {
    }

    @Deprecated
    class Inner {
    }
}
